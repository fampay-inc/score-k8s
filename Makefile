.PHONY: test

test:
	python3 internal/run_tests.py

new_provisioner:
	python3 internal/create_provisioner.py $(name)
