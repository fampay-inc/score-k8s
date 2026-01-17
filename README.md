Codebase that houses all custom provisioners used within the fam ecosystem.

## Run Tests
`make test`

## Create New Provisioner
`make new_provisioner name=foobar` will set up the directory structure for a new provisioner named `foobar`

## Directory structure
### Provisioners
Each Provisioner has it's own directory. Each provisioner directory contains 3 sub directories - one for each platform - compose (for score-compose provisioner), k8s (for score-k8s provisioner) and iaac for (score-fam-iaac provisioner). 
Each platform directory also houses a `test` directory with input and expected output yamls against which test cases are run

Example, if we have a provisioner for "ConfigMap", the directory structure will be 

```text
provisioners/
└─ configmap/
   ├─ test/
   |  └─ sample.yaml
   ├─ compose/
   |  └─ provisioner.yaml
   │  ├─ test/
   │     └─ sample_output.yaml
   ├─ k8s/
   |  └─ provisioner.yaml
   │  ├─ test/
   │     └─ sample_output.yaml
```

### Internal
Code used to run internal tools (example test cases against provisioner configs)
