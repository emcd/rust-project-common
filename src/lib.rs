//! Fixture library crate.

/// Returns true for even inputs.
pub fn is_even(n: u64) -> bool {
    n % 2 == 0
}

/// Deliberately untested: keeps coverage below 100 percent.
pub fn unused_helper(n: u64) -> u64 {
    n.saturating_add(1)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn even_is_even() {
        assert!(is_even(4));
        assert!(!is_even(5));
    }
}
