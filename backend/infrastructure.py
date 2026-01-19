import os
from kubernetes import client, config
from backend.app.models import Operative as OperativeProfile

class ClusterOrchestrator:
    def __init__(self, kube_config_path=None):
        """
        Initialize connection to K8s Cluster (The Hive).
        """
        try:
            # If running outside cluster, use kubeconfig file.
            # Default to standard location or env var
            if kube_config_path and os.path.exists(kube_config_path):
                config.load_kube_config(config_file=kube_config_path)
            else:
                # Fallback: try default ~/.kube/config or InCluster logic
                # For Nexus (RPi -> Notebook), we rely on a specific file often.
                try:
                    config.load_kube_config()
                except:
                    print("Warning: Could not load kube config. Hive Offline.")
                    self.offline = True
                    return

            self.v1 = client.CoreV1Api()
            self.offline = False
            print("Hive Connection Established.")
        except Exception as e:
            print(f"Hive Connection Error: {e}")
            self.offline = True

    def deploy_target(self, operative: OperativeProfile, challenge_id: str) -> dict:
        """
        Deploys a target pod for the operative.
        """
        if self.offline:
            return {"status": "SIMULATED", "ip": "192.168.4.2"}

        pod_name = f"target-{challenge_id}-{operative.nickname.lower()}-{operative.id[:4]}"
        
        # Simple Pod Definition (In real world, read from YAML template)
        pod_manifest = {
            "apiVersion": "v1",
            "kind": "Pod",
            "metadata": {
                "name": pod_name, 
                "namespace": "wargames",
                "labels": {"user": operative.id, "challenge": challenge_id}
            },
            "spec": {
                "containers": [{
                    "name": "vulnerable-server",
                    # Using a placeholder image or one defined in requirements
                    "image": "nginx:alpine", # Placeholder for stability
                    "ports": [{"containerPort": 80}]
                }]
            }
        }

        try:
            # Ensure namespace exists (optional check)
            self.v1.create_namespaced_pod(body=pod_manifest, namespace="wargames")
            return {"status": "DEPLOYING", "msg": "Target spinning up...", "pod": pod_name}
        except client.exceptions.ApiException as e:
            if e.reason == "Conflict":
                return {"status": "READY", "msg": "Target already exists.", "pod": pod_name}
            return {"status": "ERROR", "msg": f"Hive Error: {e.reason}"}
        except Exception as e:
            return {"status": "ERROR", "msg": f"Hive Critical: {str(e)}"}

    def get_target_ip(self, pod_name: str) -> str:
        if self.offline:
            return "192.168.4.2"
        
        try:
            pod = self.v1.read_namespaced_pod(name=pod_name, namespace="wargames")
            return pod.status.pod_ip or "Pending..."
        except:
            return "Unknown"

    def kill_target(self, pod_name: str):
        if self.offline:
            return
        
        try:
            self.v1.delete_namespaced_pod(name=pod_name, namespace="wargames")
        except:
            pass
