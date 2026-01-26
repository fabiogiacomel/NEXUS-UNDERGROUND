from flask import Flask, request, jsonify
import subprocess
import os
import uuid

app = Flask(__name__)

@app.route('/run', methods=['POST'])
def run_code():
    data = request.json
    code = data.get('code')
    if not code:
        return jsonify({"error": "No code provided"}), 400

    # Create unique filename
    filename = f"temp_{uuid.uuid4().hex}"
    c_file = f"{filename}.c"
    exe_file = f"{filename}.out"

    # Write code to file
    with open(c_file, 'w') as f:
        f.write(code)

    try:
        # Compile
        # gcc filename.c -o filename.out
        compile_process = subprocess.run(
            ['gcc', c_file, '-o', exe_file],
            capture_output=True,
            text=True,
            timeout=10
        )

        if compile_process.returncode != 0:
            return jsonify({
                "output": "",
                "error": compile_process.stderr,
                "exit_code": compile_process.returncode
            })

        # Execute
        # Timeout set to 3 seconds to prevent infinite loops
        run_process = subprocess.run(
            [f'./{exe_file}'],
            capture_output=True,
            text=True,
            timeout=3
        )

        return jsonify({
            "output": run_process.stdout,
            "error": run_process.stderr,
            "exit_code": run_process.returncode
        })

    except subprocess.TimeoutExpired:
        return jsonify({
            "output": "",
            "error": "Execution Timed Out (Infinite Loop detected)",
            "exit_code": 124
        })
    except Exception as e:
        return jsonify({
            "output": "",
            "error": str(e),
            "exit_code": 1
        })
    finally:
        # Cleanup
        if os.path.exists(c_file):
            os.remove(c_file)
        if os.path.exists(exe_file):
            os.remove(exe_file)

if __name__ == '__main__':
    # Flush output for Docker logs
    app.run(host='0.0.0.0', port=5000)
