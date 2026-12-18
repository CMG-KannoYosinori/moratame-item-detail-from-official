"""Figma の upload_assets で受け取った URL に、素材のファイルを送る。

使い方（Mac は python3、Windows は python）:
    python3 tools/figma_upload.py 対応表.tsv

対応表.tsv は「ファイルのパス<TAB>submitUrl」を1行ずつ書いたもの。
multipart で送るので、ファイル名が Figma のレイヤー名になる。
結果（imageHash と placedOnNodeId）を1行ずつ表示する。
Python の標準の機能だけで動く（Mac・Windows とも追加の導入は要らない）。
"""
import sys
import uuid
import urllib.error
import urllib.request
from pathlib import Path

TYPES = {
    ".svg": "image/svg+xml",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
}


def send(path: Path, url: str) -> str:
    boundary = uuid.uuid4().hex
    ctype = TYPES.get(path.suffix.lower(), "image/png")
    head = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{path.name}"\r\n'
        f"Content-Type: {ctype}\r\n\r\n"
    ).encode("utf-8")
    body = head + path.read_bytes() + f"\r\n--{boundary}--\r\n".encode("utf-8")
    req = urllib.request.Request(
        url, data=body, method="POST",
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as res:
            return res.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return f"エラー {e.code}: {e.read().decode('utf-8', 'replace')}"
    except urllib.error.URLError as e:
        return f"エラー: {e.reason}"


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("対応表のファイルを指定してください（例: python3 tools/figma_upload.py 対応表.tsv）")
    for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        file, _, url = line.partition("\t")
        path = Path(file.strip())
        if not path.is_file():
            print(f"{path.name} -> エラー: ファイルがありません（{path}）")
            continue
        print(f"{path.name} -> {send(path, url.strip())}", flush=True)


if __name__ == "__main__":
    main()
