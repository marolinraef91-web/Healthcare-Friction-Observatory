"""Upload the data layers to Azure Storage (ADLS Gen2 / Blob).

    python src/upload_azure.py --dry-run          # list what would be uploaded
    python src/upload_azure.py                    # upload raw, processed, curated

Authentication: set AZURE_STORAGE_CONNECTION_STRING (Azure portal -> Storage
account -> Security + networking -> Access keys -> Connection string).

Blob paths mirror the local folders:
    raw/...  processed/<table>/...  curated/<table>/...

Before uploading a layer, the existing blobs under that layer are deleted.
Parquet part files get a new random name on every pipeline run, so keeping the
old ones would silently duplicate rows in the cloud.
"""
import argparse
import os
import sys

from common import ROOT

DATA_DIR = ROOT / "data"
LAYERS = ["raw", "processed", "curated"]
DEFAULT_CONTAINER = "healthcare-friction"


def list_files(data_dir=DATA_DIR, layers=LAYERS):
    """Return [(local_path, blob_name)] for every file in the given layers."""
    files = []
    for layer in layers:
        base = data_dir / layer
        if not base.exists():
            continue
        for path in sorted(base.rglob("*")):
            if path.is_file():
                files.append((path, path.relative_to(data_dir).as_posix()))
    return files


def delete_layer(container, layer):
    """Delete everything under '<layer>/' and return how many blobs were removed.

    On storage accounts with hierarchical namespace (ADLS Gen2) folders are
    listed as blobs too, and a folder can only be deleted when it is empty.
    Deleting in reverse alphabetical order removes every path before its
    parent folder, so each folder is already empty when its turn comes."""
    names = sorted((b.name for b in container.list_blobs(name_starts_with=f"{layer}/")),
                   reverse=True)
    for name in names:
        container.delete_blob(name)
    return len(names)


def upload(container_name, layers, connection_string):
    from azure.core.exceptions import ResourceExistsError
    from azure.storage.blob import BlobServiceClient

    service = BlobServiceClient.from_connection_string(connection_string)
    try:
        service.create_container(container_name)
        print(f"created container '{container_name}'")
    except ResourceExistsError:
        print(f"container '{container_name}' already exists")
    container = service.get_container_client(container_name)

    for layer in layers:
        removed = delete_layer(container, layer)
        if removed:
            print(f"[{layer}] removed {removed} old blobs")

    files = list_files(layers=layers)
    for i, (path, blob_name) in enumerate(files, 1):
        with open(path, "rb") as handle:
            container.upload_blob(name=blob_name, data=handle, overwrite=True)
        print(f"[{i}/{len(files)}] {blob_name}")
    return len(files)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--container", default=DEFAULT_CONTAINER)
    parser.add_argument("--layers", nargs="+", default=LAYERS, choices=LAYERS)
    parser.add_argument("--dry-run", action="store_true", help="only list the files")
    args = parser.parse_args(argv)

    files = list_files(layers=args.layers)
    if not files:
        sys.exit("no files found under data/. Run python src/run_pipeline.py first.")
    total_mb = sum(p.stat().st_size for p, _ in files) / 2**20
    print(f"{len(files)} files, {total_mb:.1f} MB, layers: {', '.join(args.layers)}")

    if args.dry_run:
        for _, blob_name in files:
            print("  ", blob_name)
        return

    connection_string = os.environ.get("AZURE_STORAGE_CONNECTION_STRING")
    if not connection_string:
        sys.exit("AZURE_STORAGE_CONNECTION_STRING is not set (see the top of this file).")
    n = upload(args.container, args.layers, connection_string)
    print(f"uploaded {n} files to container '{args.container}'")


if __name__ == "__main__":
    main()
