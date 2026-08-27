# Flux CD
This directory controls the FluxCD installation on a EKS cluster.   
Docs:  https://fluxcd.io/docs/

## Summary
FluxCD implements GitOps that will keep a target K8s cluster up to date with 1 to many target Git Repos/directories. Flux uses both a target source (see example-source-repo.yaml ) and what is known in Flux lingo as a Kustomization for Git Repo to Cluster syncing.  Configured to leverage Slack for notifications.

## Contents: 
   - flux-system:  FluxCD source
       - gotk.*:  Flux K8s manifests
        - kustomization.yaml:  defines what manifests will be kept in sync. 
   - example-kustomization.yaml: Flux Kustomization manifest that defines what source and path to keep in sync
   - example-source.yaml: defines the source repo and branch
   - slack-notify.yaml:  Defines the Alerts to communicate
   - slack-provider.yaml:  Defines the Slack Channel for notification


## Secret Update

#### Create Git Secret 
https://fluxcd.io/flux/installation/configuration/deploy-key-rotation/

