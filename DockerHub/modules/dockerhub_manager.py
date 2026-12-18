"""Docker image discovery and download. Run directly or import the three flows."""
import re
import subprocess


def _docker(*args: str, timeout: int = 30) -> str | None:
    try:
        result = subprocess.run(
            ["docker", *args], capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=timeout, check=True
        )
        return result.stdout.strip()
    except FileNotFoundError:
        print("Docker CLI not found. Install Docker and check PATH.")
    except subprocess.TimeoutExpired:
        print("Docker timed out. Check the engine and network before retrying.")
    except subprocess.CalledProcessError as exc:
        print("Docker failed:", (exc.stderr or exc.stdout or str(exc)).strip())
        if args[0] in ("search", "pull"):
            print("Check Docker Desktop, internet access and the image name or tag.")
        else:
            print("Check that Docker Desktop is running.")
    except OSError as exc:
        print("Cannot start Docker:", exc)
    return None


def search_local_image_flow() -> None:
    keyword = input("Local repository or tag keyword: ").strip().casefold()
    if not keyword:
        print("Enter a non-empty keyword.")
        return
    rows = _docker("images", "--format", "{{.Repository}}:{{.Tag}}")
    if rows is None:
        return
    matches = sorted(row for row in rows.splitlines() if keyword in row.casefold())
    if not matches:
        print("No matching local images.")
        return
    print("LOCAL IMAGE")
    for row in matches:
        print(row)


def search_dockerhub_flow() -> None:
    keyword = input("Docker Hub keyword: ").strip()
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*(?:/[a-zA-Z0-9][a-zA-Z0-9_.-]*)?", keyword):
        print("Enter a search term such as nginx or namespace/name.")
        return
    rows = _docker("search", "--limit", "10", "--format",
                   "{{.Name}}\t{{.StarCount}}\t{{.Description}}", keyword)
    if rows is None:
        return
    if not rows:
        print("No Docker Hub matches.")
        return
    print(f"{'REPOSITORY':<36} {'STARS':>7}  DESCRIPTION")
    for row in rows.splitlines():
        name, stars, description = (row.split("\t", 2) + ["", ""])[:3]
        print(f"{name:<36} {stars:>7}  {description[:65]}")


def pull_image_flow() -> None:
    name = input("Docker Hub repository (e.g. alpine): ").strip()
    tag = input("Tag [latest]: ").strip() or "latest"
    component = r"[a-z0-9]+(?:(?:[._]|__|-+)[a-z0-9]+)*"
    if (not re.fullmatch(rf"{component}(?:/{component})?", name)
            or len(name) > 255
            or ("/" in name and ("." in name.split("/")[0] or name.startswith("localhost/")))):
        print("Invalid Docker Hub repository. Use lowercase name or namespace/name.")
        return
    if not re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]{0,127}", tag):
        print("Invalid image tag.")
        return
    ref = f"{name}:{tag}"
    if input(f"Pull {ref}? [y/N] ").strip().lower() not in ("y", "yes"):
        print("Pull cancelled.")
        return
    print(f"Pulling {ref} ...", flush=True)
    result = _docker("pull", ref, timeout=600)
    if result is not None:
        print(f"Image available locally: {ref}")


if __name__ == "__main__":
    actions = {"7": search_local_image_flow, "8": search_dockerhub_flow, "9": pull_image_flow}
    try:
        while True:
            choice = input("\n7 Local search | 8 Docker Hub | 9 Pull | 0 Exit\nChoice: ").strip()
            if choice == "0":
                break
            if choice in actions:
                actions[choice]()
            else:
                print("Choose 7, 8, 9 or 0.")
    except (EOFError, KeyboardInterrupt):
        print("\nSession ended.")
