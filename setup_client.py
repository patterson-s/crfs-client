import shutil
from pathlib import Path

def setup_client_viewer():
    """Copy necessary files to create client viewer deployment package"""
    
    # Define paths
    source_root = Path("C:/Users/spatt/Desktop/consulting/CRFS/services/outcome_classifier")
    client_dir = source_root / "client_viewer"
    
    # Create client directory
    client_dir.mkdir(exist_ok=True)
    (client_dir / "output").mkdir(exist_ok=True)
    (client_dir / "data").mkdir(exist_ok=True)
    
    print(f"Created client directory: {client_dir}")
    
    # Copy main files from outputs
    files_to_copy = [
        ("client_viewer.py", "app.py"),
        ("requirements.txt", "requirements.txt"),
        ("README.md", "README.md")
    ]
    
    outputs_dir = Path("/mnt/user-data/outputs")
    for source_name, dest_name in files_to_copy:
        source = outputs_dir / source_name
        dest = client_dir / dest_name
        if source.exists():
            shutil.copy2(source, dest)
            print(f"Copied {source_name} -> {dest_name}")
        else:
            print(f"Warning: {source_name} not found")
    
    # Copy summary JSON files
    output_source = source_root / "output"
    if output_source.exists():
        summary_files = list(output_source.glob("*_summary.json"))
        for summary_file in summary_files:
            dest = client_dir / "output" / summary_file.name
            shutil.copy2(summary_file, dest)
        print(f"Copied {len(summary_files)} summary files")
    
    # Copy chunks files
    chunks_paths = [
        Path("C:/Users/spatt/Desktop/consulting/CRFS/data/LVIF_PCRs/corpus/chunks.json"),
        Path("C:/Users/spatt/Desktop/consulting/CRFS/data/Unclassified_Cohort_PCRs_2022-2023/corpus/chunks.json"),
        Path("C:/Users/spatt/Desktop/consulting/CRFS/data/Unclassified_Cohort_PCRs_2024-2025/corpus/chunks.json")
    ]
    
    for i, chunks_path in enumerate(chunks_paths):
        if chunks_path.exists():
            if i == 0:
                dest = client_dir / "data" / "chunks.json"
            else:
                dest = client_dir / "data" / f"chunks{i}.json"
            shutil.copy2(chunks_path, dest)
            print(f"Copied {chunks_path.name} -> {dest.name}")
    
    print(f"\nClient viewer setup complete!")
    print(f"Directory: {client_dir}")
    print(f"To run locally: cd {client_dir} && streamlit run app.py")

if __name__ == "__main__":
    setup_client_viewer()