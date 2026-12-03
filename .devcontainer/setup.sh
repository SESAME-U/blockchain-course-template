#!/usr/bin/env bash
# Runs once when the Codespace is created. Safe to re-run.
set -euo pipefail

echo "==> Python packages"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo "==> Secret scan hook (do not disable: leaked keys cost points, even on testnets)"
git config core.hooksPath .githooks
chmod +x .githooks/pre-commit

# Bitcoin Core is needed from week 4. Installed now so the Codespace prebuild covers it.
# To upgrade, change the version and nothing else: the checksum is verified against
# the SHA256SUMS file published next to the release.
BITCOIN_VERSION="31.0"
if ! command -v bitcoind >/dev/null 2>&1; then
  echo "==> Bitcoin Core ${BITCOIN_VERSION}"
  case "$(uname -m)" in
    x86_64)  ARCH="x86_64-linux-gnu" ;;
    aarch64) ARCH="aarch64-linux-gnu" ;;
    *) echo "unsupported architecture $(uname -m)"; exit 1 ;;
  esac
  TARBALL="bitcoin-${BITCOIN_VERSION}-${ARCH}.tar.gz"
  BASE="https://bitcoincore.org/bin/bitcoin-core-${BITCOIN_VERSION}"
  TMP="$(mktemp -d)"
  curl -fsSL -o "${TMP}/${TARBALL}" "${BASE}/${TARBALL}"
  curl -fsSL -o "${TMP}/SHA256SUMS" "${BASE}/SHA256SUMS"
  (cd "${TMP}" && grep " ${TARBALL}\$" SHA256SUMS | sha256sum -c -)
  tar -xzf "${TMP}/${TARBALL}" -C "${TMP}"
  sudo install -m 0755 "${TMP}/bitcoin-${BITCOIN_VERSION}/bin/"* /usr/local/bin/
  rm -rf "${TMP}"
fi

echo "==> Ready. Try:  pytest -q lab1 -m \"not stretch\""
