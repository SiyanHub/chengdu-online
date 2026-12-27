//! CDF1 terrain masks, decoded without filtering or colour-space conversions.
//! Each of the three byte planes has its own default value. A one-bit flag
//! for each block indicates whether the samples for that block are present.
//! ZIP verifies the compressed member. The RGB CRC in the header is used for
//! independent reconstruction checks in the offline tools.

const HEADER: usize = 12;
const DIMENSIONS: [usize; 3] = [512, 1024, 2048];

/// Return the square dimension and leave RGBA8, with opaque alpha, in out.
/// The caller can reuse the buffer between tiles. No partially written
/// buffer is exposed when any packet length or offset is invalid.
pub fn unpack(src: &[u8], out: &mut Vec<u8>) -> Option<usize> {
    if src.len() < HEADER || &src[..4] != b"CDF1" || src[7] != 3 {
        return None;
    }
    let n = u16::from_le_bytes([src[4], src[5]]) as usize;
    if !DIMENSIONS.contains(&n) || !matches!(src[6], 4 | 5) {
        return None;
    }
    let edge: usize = 1 << src[6];
    let cols = n / edge;
    let bytes = cols * cols / 8;
    let mut offset = HEADER;
    let mut planes = [(0_u8, &[][..], &[][..]); 3];
    for (fill, mask, active) in &mut planes {
        *fill = *src.get(offset)?;
        offset += 1;
        *mask = src.get(offset..offset + bytes)?;
        offset += bytes;
        let len = mask.iter().map(|v| v.count_ones() as usize).sum::<usize>() * edge * edge;
        *active = src.get(offset..offset + len)?;
        offset += len;
    }
    if offset != src.len() {
        return None;
    }
    out.resize(n * n * 4, 0);
    let uniform = [planes[0].0, planes[1].0, planes[2].0, 255_u8];
    for pixel in out.chunks_exact_mut(4) {
        pixel.copy_from_slice(&uniform);
    }
    for (ch, (_, mask, samples)) in planes.into_iter().enumerate() {
        let mut rows = samples.chunks_exact(edge);
        for (i, &flags) in mask.iter().enumerate() {
            let mut bits = flags;
            while bits != 0 {
                let bit = bits.leading_zeros() as usize;
                bits &= !(0x80 >> bit);
                let block = i * 8 + bit;
                let start = edge * ((block / cols) * n + block % cols);
                for r in 0..edge {
                    let pos = (start + n * r) * 4;
                    let line = &mut out[pos..pos + edge * 4];
                    for (px, &value) in line.chunks_exact_mut(4).zip(rows.next()?) {
                        px[ch] = value;
                    }
                }
            }
        }
    }
    Some(n)
}

#[cfg(test)]
mod tests {
    use super::*;
    fn packet(n: usize, log: usize) -> Vec<u8> {
        let mut p = b"CDF1".to_vec();
        p.extend_from_slice(&(n as u16).to_le_bytes());
        p.extend_from_slice(&[log as u8, 3, 0, 0, 0, 0]);
        let half = n >> log;
        for ch in 0..3_u8 {
            p.push(17 + ch);
            let mut mask = vec![0; half * half / 8];
            if ch == 1 {
                mask[0] = 0x80;
                *mask.last_mut().unwrap() = 1;
            }
            p.extend_from_slice(&mask);
            if ch == 1 {
                let area = 1 << (2 * log);
                p.extend((0..area).map(|v| (v % 223) as u8));
                p.extend(std::iter::repeat_n(201, area));
            }
        }
        p
    }

    #[test]
    fn first_and_last_samples_and_reused_output() {
        let mut buf = Vec::new();
        for n in [1024, 512, 2048] {
            for log in [4, 5] {
                let edge = 1 << log;
                assert_eq!(unpack(&packet(n, log), &mut buf), Some(n));
                assert_eq!(buf.len(), n*n*4);
                assert_eq!(&buf[0..4], &[17, 0, 19, 255]);
                assert_eq!(buf[(n+3)*4+1], (edge+3) as u8);
                assert_eq!(buf[edge*4+1], 18);
                assert_eq!(&buf[buf.len()-4..], &[17, 201, 19, 255]);
            }
        }
    }
    #[test]
    fn truncated_or_extended_records_are_rejected_before_allocation() {
        let mut buf = vec![1,2,3];
        let mut p = packet(512, 4);
        for end in 0..p.len() {
            assert!(unpack(&p[..end], &mut buf).is_none());
        }
        p.push(0);
        assert!(unpack(&p, &mut buf).is_none());
        p[6] = 31;
        assert!(unpack(&p, &mut buf).is_none());
        assert_eq!(buf, [1,2,3]);
    }
}