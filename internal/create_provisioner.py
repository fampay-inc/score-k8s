import os
import argparse

def create_provisioner(provisioner_name):
    # Determine the directory of this script (internal/)
    script_dir = os.path.dirname(os.path.realpath(__file__))
    # Go one level up to get to ttdev-score root
    root_dir = os.path.dirname(script_dir)
    # provisioners/<name>
    provisioner_dir = os.path.join(root_dir, "provisioners", provisioner_name)

    files_to_create = {
        # root test
        os.path.join(provisioner_dir, "test", "sample.yaml"): "",

        # compose
        os.path.join(provisioner_dir, "compose", "provisioner.yaml"): f"""- uri: template://default/{provisioner_name}
  type: {provisioner_name}
  description: Provisions a {provisioner_name} for compose (no-op)
  init: |
    data: {{{{ .Params.data | default dict | toJson }}}}
  outputs: |
    name: {{{{ .State.name }}}}
  state: |
    name: {{{{ .SourceWorkload }}}}""",
        os.path.join(provisioner_dir, "compose", "test", "sample_output.yaml"): """name: test
services:
    halfblood-grpc-halfblood-grpc:
        annotations:
            compose.score.dev/workload-name: halfblood-grpc
        environment:
            DGN: DEV
            SERVER_PORT: "3000"
        hostname: halfblood-grpc
        image: foobar""",

        # k8s
        os.path.join(provisioner_dir, "k8s", "provisioner.yaml"): "",
        os.path.join(provisioner_dir, "k8s", "test", "sample_output_dev.yaml"): "",
        os.path.join(provisioner_dir, "k8s", "test", "sample_output_prod.yaml"): "",
    }

    print(f"Creating provisioner '{provisioner_name}' at {provisioner_dir}")

    for file_path, content in files_to_create.items():
        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        if not os.path.exists(file_path):
            with open(file_path, "w") as f:
                f.write(content)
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
