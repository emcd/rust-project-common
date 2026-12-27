fn main() {
    println!("cargo:rerun-if-env-changed=SETUP_WITNESS");
    match std::env::var("SETUP_WITNESS") {
        Ok(v) if v == "1" => {},
        _ => panic!("setup-build-env witness env missing"),
    }
}
