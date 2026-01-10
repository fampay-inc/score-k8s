import os
import sys
import argparse

def create_provisioner(provisioner_name):
    # Determine the directory of this script (internal/)
    script_dir = os.path.dirname(os.path.realpath(__file__))
    # Go one level up to get to ttdev-score root
    root_dir = os.path.dirname(script_dir)
    # Define the provisioners directory
    provisioners_dir = os.path.join(root_dir, 'provisioners')

    # Define the target directory for the new provisioner
    target_dir = os.path.join(provisioners_dir, provisioner_name)

    # Define the file paths to create
    files_to_create = [
        os.path.join(target_dir, 'compose', 'test', 'sample.yaml'),
        os.path.join(target_dir, 'compose', 'test', 'sample_output.yaml'),
        os.path.join(target_dir, 'k8s', 'test', 'sample.yaml'),
        os.path.join(target_dir, 'k8s', 'test', 'sample_output.yaml'),
    ]

    print(f"Creating provisioner '{provisioner_name}' at {target_dir}")

    for file_path in files_to_create:
        # Create directories if they don't exist
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        # Create empty file if it doesn't exist
        if not os.path.exists(file_path):
            with open(file_path, 'w') as f:
                pass
            print(f"Created: {file_path}")
        else:
            print(f"File already exists: {file_path}")

    print("Done.")

def main():
    parser = argparse.ArgumentParser(description="Create scaffolding for a new provisioner.")
    parser.add_argument("name", help="Name of the provisioner (e.g., foobar)")
    args = parser.parse_args()

    create_provisioner(args.name)

if __name__ == "__main__":
    main()
