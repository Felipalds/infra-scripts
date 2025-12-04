import math
import re
from kubernetes import client, config
from kubernetes.client.rest import ApiException

DRY_RUN = True 

CPU_ALLOCATION_RATIO = 16.0  # 1600%
RAM_ALLOCATION_RATIO = 1.5   # 150%


def parse_cpu(cpu_str):
    """Converts kubernetes cpu string (e.g. '1', '500m') to cores (float)."""
    if not cpu_str: return 0
    cpu_str = str(cpu_str)
    if cpu_str.endswith('m'):
        return float(cpu_str[:-1]) / 1000.0
    return float(cpu_str)

def parse_memory(mem_str):
    """Converts kubernetes memory string (e.g. '1Gi', '512Mi') to bytes."""
    if not mem_str: return 0
    mem_str = str(mem_str)
    units = {"Ki": 1024, "Mi": 1024**2, "Gi": 1024**3, "Ti": 1024**4}
    
    for unit, multiplier in units.items():
        if mem_str.endswith(unit):
            return int(float(mem_str[:-len(unit)]) * multiplier)
    
    if mem_str.isdigit():
        return int(mem_str)
    return int(mem_str)
def format_cpu(cores):
    """Formats float cores back to K8s string (milli-cores)."""
    return f"{int(cores * 1000)}m"

def format_memory(bytes_val):
    """Formats bytes back to Mi string."""
    return f"{int(bytes_val / (1024**2))}Mi"


def main():
    try:
        config.load_kube_config() # Uses your ~/.kube/config
    except Exception:
        print("Could not load kubeconfig. Ensure you are logged in.")
        return

    api = client.CustomObjectsApi()
    
    print(f"--- STARTING (DRY_RUN={DRY_RUN}) ---")
    print(f"Target Ratios -> CPU: {CPU_ALLOCATION_RATIO}x, RAM: {RAM_ALLOCATION_RATIO}x")

    try:
        # Fetch all VirtualMachines
        vms = api.list_cluster_custom_object(
            group="kubevirt.io",
            version="v1",
            plural="virtualmachines"
        )
        print(vms)
    except ApiException as e:
        print(f"Error listing VMs: {e}")
        return

    # for vm in vms.get('items', []):
    #     name = vm['metadata']['name']
    #     namespace = vm['metadata']['namespace']
    #
    #     # Navigate to resources
    #     try:
    #         template_spec = vm['spec']['template']['spec']
    #         resources = template_spec['domain']['resources']
    #         limits = resources.get('limits', {})
    #         requests = resources.get('requests', {})
    #     except KeyError:
    #         print(f"Skipping {name}: Could not find resource structure.")
    #         continue
    #
    #     # 1. CALCULATE CPU
    #     cpu_limit_raw = limits.get('cpu')
    #     if cpu_limit_raw:
    #         cpu_cores = parse_cpu(cpu_limit_raw)
    #         # Calculate Request: Limit / Ratio
    #         new_cpu_request_cores = cpu_cores / CPU_ALLOCATION_RATIO
    #         new_cpu_request_str = format_cpu(new_cpu_request_cores)
    #     else:
    #         print(f"Skipping {name}: No CPU limit set.")
    #         continue
    #
    #     # 2. CALCULATE MEMORY
    #     mem_limit_raw = limits.get('memory')
    #     if mem_limit_raw:
    #         mem_bytes = parse_memory(mem_limit_raw)
    #         # Calculate Request: Limit / Ratio
    #         new_mem_request_bytes = mem_bytes / RAM_ALLOCATION_RATIO
    #         new_mem_request_str = format_memory(new_mem_request_bytes)
    #     else:
    #         print(f"Skipping {name}: No Memory limit set.")
    #         continue
    #
    #     # 3. PREPARE PATCH
    #     print(f"VM: {name} ({namespace})")
    #     print(f"   CPU: Limit {cpu_limit_raw} -> New Request {new_cpu_request_str}")
    #     print(f"   RAM: Limit {mem_limit_raw} -> New Request {new_mem_request_str}")
    #
    #     if not DRY_RUN:
    #         # Create the patch body
    #         patch_body = {
    #             "spec": {
    #                 "template": {
    #                     "spec": {
    #                         "domain": {
    #                             "resources": {
    #                                 "requests": {
    #                                     "cpu": new_cpu_request_str,
    #                                     "memory": new_mem_request_str
    #                                 }
    #                             }
    #                         }
    #                     }
    #                 }
    #             }
    #         }
    #
    #         try:
    #             api.patch_namespaced_custom_object(
    #                 group="kubevirt.io",
    #                 version="v1",
    #                 plural="virtualmachines",
    #                 namespace=namespace,
    #                 name=name,
    #                 body=patch_body
    #             )
    #             print("   [SUCCESS] Patch applied.")
    #         except ApiException as e:
    #             print(f"   [ERROR] Failed to patch: {e}")
    #     else:
    #         print("   [DRY RUN] No changes made.")

if __name__ == "__main__":
    main()
