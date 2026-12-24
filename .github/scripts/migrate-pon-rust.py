"""Adapt the two legacy PON packages before feeds install indexes them."""
from pathlib import Path
import subprocess

if not Path("include/rust-package.mk").is_file():
    raise SystemExit(0)

changed = False
for package in ("airoha-ponctl", "airoha-pon-daemons"):
    path = Path("feeds/pon_userspace") / package / "Makefile"
    if not path.is_file():
        continue
    data = path.read_text()
    old = "include $(TOPDIR)/feeds/packages/lang/rust/rust-package.mk"
    if old not in data:
        continue
    data = data.replace(old, "include $(INCLUDE_DIR)/rust-package.mk")
    data = data.replace("PKG_BUILD_DEPENDS:=rust/host\n", "")
    data = data.replace("$(RUST_ARCH_DEPENDS)", "$(RUST_PKG_DEPENDS)")
    if package == "airoha-pon-daemons":
        # The native cargo helper builds offline. Copy locked crates with the sources.
        copy = "\t$(CP) ./src/src $(PKG_BUILD_DIR)/"
        if copy not in data:
            raise SystemExit(f"Review changed Build/Prepare in {path}")
        data = data.replace(copy, copy + "\n\t$(CP) ./ci-crates/.cargo ./ci-crates/vendor $(PKG_BUILD_DIR)/")
    if "rust/host" in data or "$(RUST_PKG_DEPENDS)" not in data:
        raise SystemExit(f"Review changed Rust dependencies in {path}")
    path.write_text(data)
    changed = True

if changed:
    subprocess.run(["./scripts/feeds", "update", "-i", "pon_userspace"], check=True)
