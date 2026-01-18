import os
import argparse

def create_provisioner(provisioner_name):
    # Determine the directory of this script (internal/)
    script_dir = os.path.dirname(os.path.realpath(__file__))
    # Go one level up to get to ttdev-score root
    root_dir = os.path.dirname(script_dir)
    # provisioners/<name>
    provisioner_dir = os.path.join(root_dir, "provisioners", provisioner_name)

    files_to_create = [
        # root test
        os.path.join(provisioner_dir, "test", "sample.yaml"),

        # compose
        os.path.join(provisioner_dir, "compose", "provisioner.yaml"),
        os.path.join(provisioner_dir, "compose", "test", "sample_output.yaml"),

        # k8s
        os.path.join(provisioner_dir, "k8s", "provisioner.yaml"),
        os.path.join(provisioner_dir, "k8s", "test", "sample_output.yaml"),
    ]

    print(f"Creating provisioner '{provisioner_name}' at {provisioner_dir}")

    for file_path in files_to_create:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        if not os.path.exists(file_path):
            with open(file_path, "w") as f:
                pass
            print(f"Created: {file_path}")
        else:
            print(f"Exists:  {file_path}")

    print("Done.")

def main():
    parser = argparse.ArgumentParser(
        description="Create scaffolding for a new provisioner"
    )
    parser.add_argument("name", help="Name of the provisioner (e.g. configmap)")
    args = parser.parse_args()

    create_provisioner(args.name)

if __name__ == "__main__":
    main()
