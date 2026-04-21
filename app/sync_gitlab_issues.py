import argparse

from .gitlab_issues import sync_gitlab_issues
from .settings import get_config


def main():
    parser = argparse.ArgumentParser(description="Fetch configured GitLab issues into the local cache.")
    parser.parse_args()

    path, count = sync_gitlab_issues(get_config())
    print(f"Stored {count} GitLab issues in {path}")


if __name__ == "__main__":
    main()
