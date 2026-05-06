import docker
import time
import os
import json
import tempfile
import uuid

# In production, use standard sizes, but for tests: smaller N
INPUT_SIZES = [10, 100, 1000, 5000]

def run_dynamic_analysis(code: str, language: str) -> dict:
    client = docker.from_env()
    
    # Write code to a temp file
    temp_dir = tempfile.mkdtemp()
    file_name = f"Main.{'java' if language == 'java' else 'py'}"
    file_path = os.path.join(temp_dir, file_name)
    
    with open(file_path, 'w') as f:
        f.write(code)

    results = []
    error_msg = None

    image = f"bigo-{language}-sandbox"
    
    # Determine the execution command prefix
    if language == "python":
        run_cmd = ["python", "/sandbox/Main.py"]
    elif language == "java":
        run_cmd = ["sh", "-c", "javac /sandbox/Main.java && java -cp /sandbox Main"]
    
    for size in INPUT_SIZES:
        try:
            # We measure time before and after container start (approx for now)
            # In a robust production environment, you'd use a runner script inside Docker.
            t0 = time.time()
            
            # Run code securely
            container = client.containers.run(
                image,
                command=run_cmd,
                volumes={temp_dir: {'bind': '/sandbox', 'mode': 'ro'}},
                network_mode="none",
                mem_limit="256m",
                memswap_limit="256m",
                cpu_quota=50000, # 0.5 CPU
                working_dir="/sandbox",
                remove=True,
                detach=False,
                environment={"INPUT_SIZE": str(size)},
                pids_limit=50 # prevent fork bombs
            )
            
            t1 = time.time()
            elapsed_ms = (t1 - t0) * 1000
            
            # Fake memory info for prototype setup - IRL use cgroups memory.usage_in_bytes
            mem_mb = size * 0.001 
            
            results.append({
                "input_size": size,
                "time_ms": elapsed_ms,
                "mem_mb": mem_mb
            })
            
        except docker.errors.ContainerError as e:
            error_msg = e.stderr.decode('utf-8')
            break
        except Exception as e:
            error_msg = str(e)
            break
            
    return {"points": results, "error": error_msg}
