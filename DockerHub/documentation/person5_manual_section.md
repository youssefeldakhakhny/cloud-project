## 12. Search Local Images

Choose **7** and enter part of a repository name or tag, such as `ubuntu` or `latest`. Matching local images appear as repository and tag pairs. Matching ignores case. An empty list means no installed image matches. This operation does not download anything.

## 13. Search DockerHub

Choose **8** and enter a term such as `nginx`. Up to ten results show repository names, stars and descriptions. Search requires internet access. If the request times out, check Docker Desktop and connectivity, then retry.

## 14. Pull Docker Image

Choose **9**. Enter `alpine` as the repository. Press Enter to accept `latest` or enter a specific tag. Verify the displayed name and type `y` to download. Press Enter or type `n` to cancel. A successful pull makes the image available locally without running a container. Verify it with option **4** or `docker images alpine`.

Use a lowercase repository name or namespace/name. If a pull fails, check the tag, repository visibility, internet access and Docker engine status.
