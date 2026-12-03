//! Coverage prototype fixture: two live branches, one dead.

/// Returns true for even inputs.
pub fn is_even(n: u64) -> bool {
    n % 2 == 0
}

/// Untested helper, exists to keep coverage below 100 percent.
pub fn unused_helper(x: u64) -> u64 {
    x.saturating_add(1)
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
