//! Per-member, random access to the city's standard ZIP libraries.
//! Only the central directory and offsets live in memory. Zstandard data is
//! expanded on a blocking worker, checked and sent without writing temp files.
use std::{
    collections::HashMap,
    fs::{self, File},
    io::{self, BufReader, Read, Seek, SeekFrom},
    path::{Path, PathBuf},
    sync::Arc,
};
use zip::{CompressionMethod as Method, ZipArchive};
const LIMIT: u64 = 192 * 1024 * 1024;
#[derive(Clone, Debug)]
pub struct Member {
    archive: Arc<PathBuf>,
    offset: u64,
    compressed: usize,
    pub size: usize,
    pub crc: u32,
    stored: bool,
}
fn invalid(what: &str) -> io::Error {
    io::Error::new(io::ErrorKind::InvalidData, what)
}
impl Member {
    fn decode(&self) -> io::Result<Vec<u8>> {
        let mut f = File::open(self.archive.as_ref())?;
        f.seek(SeekFrom::Start(self.offset))?;
        let mut data = vec![0; self.compressed];
        f.read_exact(&mut data)?;
        let buf = if self.stored {
            data
        } else {
            zstd::bulk::decompress(&data, self.size)?
        };
        if self.size != buf.len() || crc32fast::hash(&buf) != self.crc {
            return Err(invalid("city asset checksum mismatch"));
        }
        Ok(buf)
    }
    pub async fn bytes(&self) -> io::Result<Vec<u8>> {
        let member = self.clone();
        tokio::task::spawn_blocking(move || member.decode())
            .await
            .map_err(io::Error::other)?
    }
}
#[derive(Default, Clone)]
pub struct Library(Arc<HashMap<PathBuf, Member>>);
impl Library {
    pub fn open(root: &Path) -> io::Result<Self> {
        let dir = root.join("city/library");
        if !dir.try_exists()? {
            return Ok(Self::default());
        }
        if dir.canonicalize()? != dir {
            return Err(invalid("indirect library path"));
        }
        let mut records = HashMap::new();
        for entry in fs::read_dir(&dir)? {
            let p = entry?.path();
            if p.extension().is_none_or(|e| e != "zip") {
                continue;
            }
            let stem = p
                .file_stem()
                .and_then(|s| s.to_str())
                .ok_or_else(|| invalid("non-Unicode library path"))?;
            if !stem.chars().all(|c| c.is_ascii_lowercase()) || p.canonicalize()? != p {
                return Err(invalid("unexpected library name"));
            }
            let name = Arc::new(p.clone());
            let f = File::open(&p)?;
            let len = f.metadata()?.len();
            let mut archive = ZipArchive::new(BufReader::with_capacity(128 * 1024, f))
                .map_err(io::Error::other)?;
            for i in 0..archive.len() {
                let f = archive.by_index_raw(i).map_err(io::Error::other)?;
                let rel = f
                    .enclosed_name()
                    .ok_or_else(|| invalid("invalid tile path"))?;
                let stored = f.compression() == Method::Stored;
                if !f.is_file()
                    || !rel.starts_with(stem)
                    || !f.name().split('/').all(|s| {
                        !s.is_empty() && !s.starts_with('.') && !s.contains(['\\', ':', '\0'])
                    })
                    || !(stored || f.compression() == Method::Zstd)
                    || f.size() > LIMIT
                    || f.compressed_size() > LIMIT
                    || f.data_start().saturating_add(f.compressed_size()) > len
                    || stored && f.size() != f.compressed_size()
                {
                    return Err(invalid("invalid city archive entry"));
                }
                let m = Member {
                    archive: name.clone(),
                    offset: f.data_start(),
                    compressed: f.compressed_size() as usize,
                    size: f.size() as usize,
                    stored,
                    crc: f.crc32(),
                };
                if records.insert(Path::new("city/v2").join(rel), m).is_some() {
                    return Err(invalid("duplicate tile in library"));
                }
            }
        }
        Ok(Self(Arc::new(records)))
    }
    pub fn get(&self, path: &Path) -> Option<&Member> {
        self.0.get(path)
    }
    pub fn len(&self) -> usize {
        self.0.len()
    }
    pub fn verify(&self, root: &Path) -> io::Result<()> {
        let mut count = 0;
        let mut total = 0;
        for (path, member) in self.0.iter() {
            let b = member
                .decode()
                .map_err(|e| io::Error::new(e.kind(), format!("{}: {e}", path.display())))?;
            let local = root.join(path);
            if local.try_exists()? {
                if local.canonicalize()? != local || fs::read(&local)? != b {
                    return Err(invalid(&format!(
                        "loose vs archived mismatch: {}",
                        path.display()
                    )));
                }
                count += 1
            }
            total += b.len()
        }
        println!(
            "verified {} entries, {} expanded bytes, {} matched loose copies",
            self.len(),
            total,
            count
        );
        Ok(())
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    use std::io::Write;
    use zip::write::SimpleFileOptions;
    #[test]
    fn verify_stored_and_zstd() -> io::Result<()> {
        let root = std::env::temp_dir().canonicalize()?.join(format!(
            "chengdu-test-{}-{}",
            std::process::id(),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        let dir = root.join("city/library");
        fs::create_dir_all(&dir)?;
        let path = dir.join("solid.zip");
        let mut z = zip::ZipWriter::new(File::create(&path)?);
        for (index, method) in [Method::Stored, Method::Zstd].into_iter().enumerate() {
            z.start_file(
                format!("solid/{index}.bin"),
                SimpleFileOptions::default().compression_method(method),
            )?;
            z.write_all(b"sample tile")?
        }
        drop(z.finish()?);
        let lib = Library::open(&root)?;
        assert_eq!(lib.len(), 2);
        lib.verify(&root)?;
        let mut m = lib.get(Path::new("city/v2/solid/1.bin")).unwrap().clone();
        assert_eq!(m.decode()?, b"sample tile");
        m.crc ^= 1;
        assert!(m.decode().is_err());
        fs::remove_file(path)?;
        fs::remove_dir(dir)?;
        fs::remove_dir(root.join("city"))?;
        fs::remove_dir(root)?;
        Ok(())
    }
}
