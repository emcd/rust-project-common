//! Fixture library crate.

/// Doubles the input, saturating.
pub fn double(n: u64) -> u64 {
    n.saturating_mul(2)
}

/// Deliberately untested: keeps coverage below 100 percent.
pub fn unused_triple(n: u64) -> u64 {
    n.saturating_mul(3)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn doubles() {
        assert_eq!(double(21), 42);
        assert_eq!(double(0), 1); // DELIBERATE FAILURE
    }
}
