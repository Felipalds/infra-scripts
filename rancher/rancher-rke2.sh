#!/bin/bash

# RKE2

curl -sfL https://get.rke2.io | sh -

systemctl enable rke2-server.service

systemctl start rke2-server.service

journalctl -u rke2-server -f


# HELM
curl -fsSL -o get_helm.sh https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-4
chmod 700 get_helm.sh
./get_helm.sh

# KUBECTL
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl
export KUBECONFIG=/etc/rancher/rke2/rke2.yaml



# RANCHER
kubectl create namespace cattle-system

helm repo add rancher-latest https://releases.rancher.com/server-charts/latest

kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.19.1/cert-manager.yaml

helm repo add jetstack https://charts.jetstack.io

helm repo update

helm install rancher rancher-latest/rancher   --namespace cattle-system   --set hostname=$HOSTNAME  --set bootstrapPassword=admin --set replicas=1
