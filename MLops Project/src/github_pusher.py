import subprocess
import os


def git_push(config: dict) -> None:
    repo_path  = config["github"]["repo_path"]
    remote     = config["github"]["remote"]
    branch     = config["github"]["branch"]
    message    = config["github"]["commit_message"]
    model_path = config["artifacts"]["model_output_path"]
    api_path   = config["artifacts"]["api_path"]

    def run(cmd: list) -> bool:
        result = subprocess.run(cmd, cwd=repo_path, capture_output=True, text=True)
        print(f"[github_pusher] {' '.join(cmd)}")
        if result.stdout.strip():
            print(result.stdout.strip())
        if result.stderr.strip():
            print(result.stderr.strip())
        return result.returncode == 0

    run(["git", "add", model_path, api_path])

    committed = run(["git", "commit", "-m", message])

    if not committed:
        print("[github_pusher] Nothing new to commit — skipping push.")
        return

    pushed = run(["git", "push", remote, branch])
    if not pushed:
        raise RuntimeError("Git push failed — check credentials and remote.")

    print("[github_pusher] Push successful.")
