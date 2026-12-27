//! Closed-hand Sichuan-style discard puzzles. Three suits, nine ranks,
//! four copies per rank. Count only tiles outside the original fourteen:
//! the chosen discard is visible and cannot be drawn again.
type Hand = [u8; 27];

fn groups(tiles: &mut Hand, start: usize) -> bool {
    let Some(i) = (start..27).find(|&i| tiles[i] != 0) else {
        return true;
    };
    if tiles[i] >= 3 {
        tiles[i] -= 3;
        let solved = groups(tiles, i);
        tiles[i] += 3;
        if solved {
            return true;
        }
    }
    if i % 9 > 6 || tiles[i + 1] == 0 || tiles[i + 2] == 0 {
        return false;
    }
    for t in &mut tiles[i..i + 3] {
        *t -= 1;
    }
    let solved = groups(tiles, i);
    for t in &mut tiles[i..i + 3] {
        *t += 1;
    }
    solved
}

fn complete(tiles: &mut Hand) -> bool {
    // Four identical closed tiles also form two pairs.
    if tiles.iter().all(|n| n % 2 == 0) {
        return true;
    }
    for i in 0..27 {
        if tiles[i] >= 2 {
            tiles[i] -= 2;
            let solved = groups(tiles, 0);
            tiles[i] += 2;
            if solved {
                return true;
            }
        }
    }
    false
}

/// One bit per winning draw. A suit is encoded by nine three-bit counts.
/// Return zero on invalid inputs, an illegal discard or a hand with no waits.
#[cfg_attr(target_arch = "wasm32", unsafe(no_mangle))]
pub extern "C" fn cd_tea_waits(wan: u32, tong: u32, tiao: u32, missing: u32, out: u32) -> u32 {
    let (missing, out) = (missing as usize, out as usize);
    if missing >= 3 || out >= 27 {
        return 0;
    }
    let mut tiles = [0; 27];
    let mut size = 0;
    for (suit, word) in [wan, tong, tiao].into_iter().enumerate() {
        if word >= 1 << 27 {
            return 0;
        }
        for rank in 0..9 {
            let n = ((word >> (3 * rank)) & 7) as u8;
            if n > 4 {
                return 0;
            }
            tiles[suit * 9 + rank] = n;
            size += n;
        }
    }
    if size != 14 || tiles[out] == 0 {
        return 0;
    }
    let original = tiles;
    tiles[out] -= 1;
    if tiles[9 * missing..9 * missing + 9].iter().any(|&n| n != 0) {
        return 0;
    }
    let mut mask = 0;
    for (i, &count) in original.iter().enumerate() {
        if count == 4 || i / 9 == missing {
            continue;
        }
        tiles[i] += 1;
        if complete(&mut tiles) {
            mask |= 1 << i;
        }
        tiles[i] -= 1;
    }
    mask
}

#[cfg(test)]
mod tests {
    use super::*;

    fn suit(digits: &str) -> u32 {
        digits.bytes().map(|d| 1 << (3 * (d - b'1'))).sum()
    }

    fn draws(w: &str, t: &str, s: &str, missing: u32, out: u32) -> Vec<usize> {
        let mask = cd_tea_waits(suit(w), suit(t), suit(s), missing, out);
        (0..27).filter(|i| mask & (1 << i) != 0).collect()
    }

    #[test]
    fn both_ends_of_a_sequence_and_an_explicit_void() {
        // 123 456 78 + 222 55, with a single bamboo to discard.
        assert_eq!(draws("12345678", "22255", "3", 2, 20), [2, 5, 8]);
        assert!(draws("12345678", "22255", "3", 2, 2).is_empty());
        assert!(draws("12345678", "22255", "3", 1, 20).is_empty());
        assert!(draws("12345678", "22255", "3", 2, 19).is_empty());
    }

    #[test]
    fn pairs_do_not_require_any_sequences() {
        assert_eq!(draws("114477", "2255889", "3", 2, 20), [17]);
        assert_eq!(draws("111144", "2255889", "3", 2, 20), [17]);
    }

    #[test]
    fn tile_boundaries_and_exhausted_waits() {
        // 123 123 11 + 555 888. Discarding the fourth one does not
        // leave a fifth one available to finish the pair.
        let waits = draws("11112233", "555888", "", 2, 0);
        assert!(!waits.contains(&0));
        // No 8-9-1 sequence spanning a suit boundary.
        let waits = draws("12389", "155566677", "", 2, 9);
        assert!(waits.iter().all(|&i| i < 9));
        let mut cross = [0; 27];
        for i in [7, 8, 9] {
            cross[i] = 1;
        }
        assert!(!groups(&mut cross, 0));
    }

    #[test]
    fn a_pure_hand_can_have_nine_waits() {
        assert_eq!(
            draws("1112345678999", "", "1", 2, 18),
            (0..9).collect::<Vec<_>>()
        );
    }

    #[test]
    fn malformed_words_and_missing_tiles() {
        for input in [
            (u32::MAX, 0, 0, 1, 0),
            (7, 0, 0, 2, 0),
            (0, 0, 0, 0, 0),
            (1, 1, 1, 3, 28),
            (suit("1112345678999"), 1, 0, 2, 31),
            (suit("1112345678999"), 1, 0, 3, 0),
            (suit("1112345678999"), 1, 0, 2, 10),
        ] {
            let (a, b, c, d, e) = input;
            assert_eq!(cd_tea_waits(a, b, c, d, e), 0);
        }
    }
}
