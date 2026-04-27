import subprocess
import os


def git_push(config: dict) -> None:
    """
    Stage the trained model (.pkl) and FastAPI code, then push to GitHub.
    Requires git to be initialized and a remote configured in the repo.
    """
    repo_path   = config["github"]["repo_path"]
    remote      = config["github"]["remote"]
    branch      = config["github"]["branch"]
    message     = config["github"]["commit_message"]
    model_path  = config["artifacts"]["model_output_path"]
    api_path    = config["artifacts"]["api_path"]

    def run(cmd: list, cwd: str) -> None:
        result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(
                f"Git command failed: {' '.join(cmd)}\n"
                f"stderr: {result.stderr}"
            )
        print(f"[github_pusher] {' '.join(cmd)}")
        if result.stdout.strip():
            print(result.stdout.strip())

    # Stage only the model and API files
    run(["git", "add", model_path, api_path], cwd=repo_path)
    run(["git", "commit", "-m", message], cwd=repo_path)
    run(["git", "push", remote, branch], cwd=repo_path)
    print("[github_pusher] Push successful.")


if __name__ == "__main__":
    import sys
    sys.path.insert(0, ".")
    from src.data_loader import load_config
    cfg = load_config()
    git_push(cfg)
