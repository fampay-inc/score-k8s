import os
import sys
import shutil
import subprocess
import glob
from dataclasses import dataclass
from typing import List, Optional, Tuple

# ──────────────────────────────
# ANSI colors
# ──────────────────────────────
RED = '\033[91m'
GREEN = '\033[92m'
YELLOW = '\033[93m'
BOLD = '\033[1m'
RESET = '\033[0m'


# ──────────────────────────────
# Constants
# ──────────────────────────────
PLATFORMS = ["compose", "k8s"]

PLATFORM_OUTPUT_MAP = {
    "compose": "compose.yaml",
    "k8s": "manifests.yaml",
}

PLATFORM_GENERATE_FLAGS = {
    "score-compose": ["--image", "foobar"],
    "score-k8s": ["--image", "foobar", "--namespace", "test", "--generate-namespace"],
}


# ──────────────────────────────
# Errors
# ──────────────────────────────
@dataclass
class CommandError(Exception):
    cmd: List[str]
    cwd: Optional[str]
    stdout: str
    stderr: str
    returncode: int

    def __str__(self) -> str:
        location = f"(cwd={self.cwd})" if self.cwd else ""
        return (
            f"Command failed {location}\n"
            f"  cmd: {' '.join(self.cmd)}\n"
            f"  exit code: {self.returncode}\n"
            f"  stdout:\n{self.stdout}\n"
            f"  stderr:\n{self.stderr}"
        )


# ──────────────────────────────
# Helpers
# ──────────────────────────────
def info(msg: str):
    print(f"{BOLD}{msg}{RESET}")


def success(msg: str):
    print(f"{GREEN}{msg}{RESET}")


def warn(msg: str):
    print(f"{YELLOW}{msg}{RESET}")


def error(msg: str):
    print(f"{RED}{msg}{RESET}")


def run_command(cmd: List[str], cwd: Optional[str] = None) -> str:
    info(f"Running: {' '.join(cmd)}")
    result = subprocess.run(
        cmd,
        cwd=cwd,
        text=True,
        capture_output=True,
    )

    if result.returncode != 0:
        raise CommandError(
            cmd=cmd,
            cwd=cwd,
            stdout=result.stdout,
            stderr=result.stderr,
            returncode=result.returncode,
        )

    success("OK")
    return result.stdout


def require_tool(name: str) -> None:
    if not shutil.which(name):
        raise RuntimeError(f"Required tool not found: {name}")


# ──────────────────────────────
# Core logic
# ──────────────────────────────
def collect_provisioners(root_dir: str, platform: str) -> List[str]:
    prov_dir = os.path.join(root_dir, "provisioners")
    if not os.path.isdir(prov_dir):
        return []

    paths = []
    for name in os.listdir(prov_dir):
        yaml_path = os.path.join(prov_dir, name, platform, "provisioner.yaml")
        if os.path.exists(yaml_path):
            paths.append(yaml_path)

    return paths


def collect_patches(root_dir: str, env: str) -> List[str]:
    patches_dir = os.path.join(root_dir, "patches")
    if not os.path.isdir(patches_dir):
        return []

    patches = []
    for path in sorted(glob.glob(os.path.join(patches_dir, "*.tpl"))):
        base = os.path.basename(path)
        if env == "dev" and "prod" in base:
            continue
        if env == "prod" and "dev" in base:
            continue
        patches.append(path)

    return patches


def run_platform_tests(
    root_dir: str,
    test_root: str,
    platform: str,
    env: Optional[str],
) -> None:
    tool = f"score-{platform}"
    require_tool(tool)

    env_label = env or "default"
    workdir = os.path.join(test_root, platform, env_label)
    os.makedirs(workdir, exist_ok=True)

    shutil.copy(
        os.path.join(os.path.dirname(__file__), "golden.yaml"),
        os.path.join(workdir, "golden.yaml"),
    )

    # Init
    init_cmd = [tool, "init", "--no-sample"]
    for prov in collect_provisioners(root_dir, platform):
        init_cmd += ["--provisioners", prov]

    if platform == "k8s" and env:
        for patch in collect_patches(root_dir, env):
            init_cmd += ["--patch-templates", patch]

    run_command(init_cmd, cwd=workdir)

    # Generate
    gen_cmd = [tool, "generate"]
    gen_cmd += PLATFORM_GENERATE_FLAGS.get(tool, [])
    gen_cmd.append("golden.yaml")

    run_command(gen_cmd, cwd=workdir)

    # Validate output
    output = PLATFORM_OUTPUT_MAP[platform]
    output_path = os.path.join(workdir, output)
    if not os.path.exists(output_path):
        raise RuntimeError(f"{output} not generated")

    if platform == "k8s":
        if shutil.which("kubeconform"):
            run_command(
                ["kubeconform", "-summary", "-ignore-missing-schemas", output],
                cwd=workdir,
            )
        else:
            warn("kubeconform not found, skipping")

        if shutil.which("kubectl"):
            run_command(
                ["kubectl", "apply", "--dry-run=client", "-f", output],
                cwd=workdir,
            )
        else:
            warn("kubectl not found, skipping")

    # Cleanup score state
    state_dir = os.path.join(workdir, f".{tool}")
    if os.path.isdir(state_dir):
        shutil.rmtree(state_dir)


# ──────────────────────────────
# Entry point
# ──────────────────────────────
def main() -> int:
    script_dir = os.path.dirname(os.path.realpath(__file__))
    root_dir = os.path.dirname(os.path.dirname(os.path.dirname(script_dir)))
    test_root = os.path.join(script_dir, "temp_test")

    if os.path.exists(test_root):
        shutil.rmtree(test_root)
    os.makedirs(test_root)

    target_env = os.environ.get("TEST_ENV")
    info("Running golden tests")
    info(f"TEST_ENV={target_env or 'all'}")

    failures = []

    try:
        for platform in PLATFORMS:
            envs = (
                [target_env]
                if platform == "k8s" and target_env
                else ["dev", "prod"] if platform == "k8s"
                else [None]
            )

            for env in envs:
                label = f"{platform}/{env or 'default'}"
                info(f"\n=== {label} ===")
                try:
                    run_platform_tests(root_dir, test_root, platform, env)
                    success(f"[PASS] {label}")
                except Exception as e:
                    error(f"[FAIL] {label}")
                    print(e)
                    failures.append(label)

        if failures:
            error(f"\nFailed tests: {', '.join(failures)}")
            return 1

        success("\nAll golden tests passed")
        return 0

    finally:
        shutil.rmtree(test_root, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
