import os
import sys
import glob
import subprocess
import shutil
import difflib
import re

# ANSI escape codes for colors
RED = '\033[91m'
GREEN = '\033[92m'
YELLOW = '\033[93m'
BOLD = '\033[1m'
RESET = '\033[0m'
PLATFORMS = ['compose', 'k8s']
# map platform to expected output file
PLATFORM_OUTPUT_MAP = {
    'compose': 'compose.yaml',
    'k8s': 'manifests.yaml'
}
# Additional flags passed to the generate command
PLATFORM_GENERATE_FLAGS = {
    "score-compose": ["--image", "foobar"],
    "score-k8s": ["--image", "foobar", "--namespace", "test", "--generate-namespace"]
}

PLATFORM_INIT_FLAGS = {
    'score-compose': ['--no-sample', '--provisioners', '{provisioner_yaml}'],
    'score-k8s': ['--no-sample', '--provisioners', '{provisioner_yaml}']
}

def get_provisioners(root_dir):
    provisioners_dir = os.path.join(root_dir, 'provisioners')
    if not os.path.exists(provisioners_dir):
        return []
    
    provisioners = []
    for item in os.listdir(provisioners_dir):
        item_path = os.path.join(provisioners_dir, item)
        if os.path.isdir(item_path):
            provisioners.append(item)
    return provisioners

def validate_provisioner(root_dir, provisioner_name):
    provisioner_path = os.path.join(root_dir, 'provisioners', provisioner_name)
    errors = []

    for platform in PLATFORMS:
        platform_dir = os.path.join(provisioner_path, platform)
        if not os.path.isdir(platform_dir):
            errors.append(f"Missing directory: {platform}")
            continue

        # Check for provisioner.yaml
        curr_prov_yaml = os.path.join(platform_dir, 'provisioner.yaml')
        if not os.path.isfile(curr_prov_yaml):
            errors.append(f"Missing file: {platform}/provisioner.yaml")
            
        # Check for platform test directory (for outputs)
        platform_test_dir = os.path.join(platform_dir, 'test')
        if not os.path.isdir(platform_test_dir):
            errors.append(f"Missing directory: {platform}/test")

    # Check for shared test directory
    shared_test_dir = os.path.join(provisioner_path, 'test')
    if not os.path.isdir(shared_test_dir):
        errors.append(f"Missing shared test directory: {provisioner_name}/test")
        return errors

    # Check for test pairs
    yaml_files = glob.glob(os.path.join(shared_test_dir, '*.yaml'))
    input_yamls = [f for f in yaml_files if not f.endswith('_output.yaml')]
    
    if not input_yamls:
            errors.append(f"No test input YAMLs found in {provisioner_name}/test")
    
    target_env = os.environ.get('TEST_ENV')

    for input_yaml in input_yamls:
        base_name = os.path.basename(input_yaml)[:-5] # remove .yaml
        
        for platform in PLATFORMS:
            platform_test_dir = os.path.join(provisioner_path, platform, 'test')
            
            if platform == 'compose':
                # Compose: expect single output file
                output_yaml = os.path.join(platform_test_dir, f"{base_name}_output.yaml")
                if not os.path.isfile(output_yaml):
                    errors.append(f"Missing output file for {base_name} in {platform}/test. Expected {base_name}_output.yaml")
            
            elif platform == 'k8s':
                # K8s: expect dev and prod output files
                # If TEST_ENV is set, only check that one. Otherwise check both.
                envs_to_check = [target_env] if target_env else ['dev', 'prod']
                
                for env in envs_to_check:
                    output_file = os.path.join(platform_test_dir, f"{base_name}_output_{env}.yaml")
                    if not os.path.isfile(output_file):
                        errors.append(f"Missing {env} output file for {base_name} in {platform}/test. Expected {base_name}_output_{env}.yaml")
    
    return errors

def compare_outputs(expected_output, generated_output, expected_filename, generated_label):
    expected_lines = expected_output.strip().splitlines()
    generated_lines = generated_output.strip().splitlines()
    
    if len(expected_lines) != len(generated_lines):
        return list(difflib.unified_diff(
            expected_lines, 
            generated_lines, 
            fromfile=expected_filename, 
            tofile=generated_label,
            lineterm=''
        ))
    
    for i, (exp_line, gen_line) in enumerate(zip(expected_lines, generated_lines)):
        if exp_line == gen_line:
            continue
        
        # Check for placeholders
        if '{Guid}' in exp_line:
            parts = exp_line.split('{Guid}')
            regex_parts = [re.escape(p) for p in parts]
            pattern = "^" + "[a-zA-Z0-9]+".join(regex_parts) + "$"
            
            if re.match(pattern, gen_line):
                continue
        
        # Mismatch found
        # TODO(yogesh) This will create a red herring. We are matching {Guid} regexes but the difflib doesn't know that
        return list(difflib.unified_diff(
            expected_lines, 
            generated_lines, 
            fromfile=expected_filename, 
            tofile=generated_label,
            lineterm=''
        ))
            
    return []

def verify_provisioner_test_files(tool_name, provisioner_path, platform, env, errors):
    shared_test_dir = os.path.join(provisioner_path, 'test')
    platform_test_dir = os.path.join(provisioner_path, platform, 'test')
    
    yaml_files = glob.glob(os.path.join(shared_test_dir, '*.yaml'))
    input_yamls = [f for f in yaml_files if not f.endswith('_output.yaml')]

    for input_yaml in input_yamls:
        base_name = os.path.basename(input_yaml)
        
        extra_flags = PLATFORM_GENERATE_FLAGS.get(tool_name, [])
        # We need to run generate against the input file in shared dir
        # But score-compose/k8s generate might expect the file in cwd or absolute path
        # Let's use absolute path for input
        
        cmd_generate = [tool_name, 'generate'] + extra_flags + [input_yaml]
        
        generated_file = PLATFORM_OUTPUT_MAP.get(platform)
        
        # We run in platform_test_dir so generated file appears there (or we move it)
        # score-compose generate creates compose.yaml in CWD.
        
        try:
            # Run command in platform_test_dir
            subprocess.run(cmd_generate, cwd=platform_test_dir, capture_output=True, text=True, check=True)
            
            # Check execution output file
            generated_file_path = os.path.join(platform_test_dir, generated_file)
            if not os.path.isfile(generated_file_path):
                 errors.append(f"Expected output file {generated_file} not found after generating {base_name}")
                 continue
            
            with open(generated_file_path, 'r') as f:
                generated_output = f.read()

        except subprocess.CalledProcessError as e:
            errors.append(f"Failed to generate for {base_name} with {tool_name}: {e.stderr}")
            continue
        finally:
            # Cleanup generated file
            generated_file_path = os.path.join(platform_test_dir, generated_file)
            if os.path.exists(generated_file_path):
                os.remove(generated_file_path)

        # Determine expected output file based on platform/env
        if env:
            expected_output_file = os.path.join(platform_test_dir, base_name[:-5] + f'_output_{env}.yaml')
        else:
            expected_output_file = os.path.join(platform_test_dir, base_name[:-5] + '_output.yaml')

        if not os.path.isfile(expected_output_file):
            errors.append(f"Missing expected output file: {expected_output_file}")
            continue
        
        with open(expected_output_file, 'r') as f:
            expected_output = f.read()

        diff = compare_outputs(expected_output, generated_output, 
                             f'Expected {os.path.basename(expected_output_file)}', 
                             f'Generated from {base_name}')
        
        if diff:
            error_suffix = f"({platform}, {env})" if env else f"({platform})"
            error_msg = f"Output mismatch for {base_name} {error_suffix}:\n" + "\n".join(diff)
            errors.append(error_msg)

def run_provisioner_tests(root_dir, provisioner_name):
    provisioner_path = os.path.join(root_dir, 'provisioners', provisioner_name)
    errors = []
    
    for platform in PLATFORMS:
        tool_name = f"score-{platform}"
        if not shutil.which(tool_name):
             errors.append(f"Tool not found: {tool_name}. Skipping execution tests for {platform}.")
             continue

        platform_dir = os.path.join(provisioner_path, platform)
        if not os.path.isdir(platform_dir):
             continue # Already caught by validation, but skip here
        
        provisioner_yaml = os.path.join(platform_dir, 'provisioner.yaml')
        if not os.path.isfile(provisioner_yaml):
             continue

        # 1. Init
        # We still need platform_test_dir for init because it creates .score-compose there
        platform_test_dir = os.path.join(platform_dir, 'test')
        if not os.path.isdir(platform_test_dir):
            continue

        # Determine environments to test
        # k8s -> dev, prod (or specific TEST_ENV)
        # compose -> single run (env=None)
        
        environments = []
        if platform == 'k8s':
            target_env = os.environ.get('TEST_ENV')
            if target_env:
                environments = [target_env]
            else:
                environments = ['dev', 'prod']
        else:
            environments = [None]

        for env in environments:
            # Run init
            init_flags = PLATFORM_INIT_FLAGS.get(tool_name, [])
            cmd_init = [tool_name, 'init']
            
            for flag in init_flags:
                if flag == '{provisioner_yaml}':
                    cmd_init.append(provisioner_yaml)
                else:
                    cmd_init.append(flag)
            
            # Apply patches if available
            patches_dir = os.path.join(root_dir, 'patches', platform)
            if os.path.isdir(patches_dir):
                patch_files = sorted(glob.glob(os.path.join(patches_dir, '*.tpl')))
                
                for patch_file in patch_files:
                    base_name = os.path.basename(patch_file)
                    
                    # Filter k8s patches based on environment
                    if platform == 'k8s' and env:
                        if env == 'dev' and 'prod' in base_name:
                            continue
                        if env == 'prod' and 'dev' in base_name:
                            continue
                            
                    cmd_init.extend(['--patch-templates', patch_file])
            
            debug_env = env if env else "default"
            print(f"DEBUG: Running init command for {platform}/{debug_env}: {' '.join(cmd_init)}")
            try:
                subprocess.check_output(cmd_init, cwd=platform_test_dir, stderr=subprocess.STDOUT)
            except subprocess.CalledProcessError as e:
                errors.append(f"Failed to run {tool_name} init in {platform_test_dir} for {debug_env}: {e.output.decode()}")
                continue
            
            try:
                # 2. Generate yamls for `tool_name` and Verify against expected golden files
                verify_provisioner_test_files(tool_name, provisioner_path, platform, env, errors)
            
            finally:
                # Cleanup init state directory
                dot_dir = os.path.join(platform_test_dir, f".{tool_name}")
                if os.path.isdir(dot_dir):
                    shutil.rmtree(dot_dir)

    return errors

def main():
    script_dir = os.path.dirname(os.path.realpath(__file__))
    root_dir = os.path.dirname(script_dir)
    
    print(f"{BOLD}Running tests in {root_dir}...{RESET}")
    print(f"TEST_ENV: {os.environ.get('TEST_ENV', 'unset (defaulting to all)')}\n")

    provisioners = get_provisioners(root_dir)
    if not provisioners:
        print(f"{RED}No provisioners found.{RESET}")
        return 1

    success_count = 0
    failure_count = 0
    results = {}

    for prov in provisioners:
        print(f"Testing provisioner: {prov}...")
        
        # Validation is currently commented out to focus on execution logic debug
        validation_errors = validate_provisioner(root_dir, prov)
        if validation_errors:
           results[prov] = validation_errors
           failure_count += 1
           print(f"  {RED}Validation Failed{RESET}")
           continue
            
        # 2. Execution
        execution_errors = run_provisioner_tests(root_dir, prov)
        if execution_errors:
            results[prov] = execution_errors
            failure_count += 1
            print(f"  {RED}Execution Failed{RESET}")
        else:
            results[prov] = []
            success_count += 1
            print(f"  {GREEN}Passed{RESET}")

    print(f"\n{BOLD}=== Summary ==={RESET}")
    for prov, errors in results.items():
        if not errors:
            print(f"{GREEN}[PASS]{RESET} {prov}")
        else:
            print(f"{RED}[FAIL]{RESET} {prov}")
            for err in errors:
                for line in err.splitlines():
                    print(f"  {line}")

    print(f"\nPassed: {GREEN}{success_count}{RESET}")
    print(f"Failed: {RED}{failure_count}{RESET}")

    if failure_count > 0:
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
