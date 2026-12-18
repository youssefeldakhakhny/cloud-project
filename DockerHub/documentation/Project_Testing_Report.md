# Cloud Management System
## Project and testing report · Integration draft

The Python menu delegates virtual machines to QEMU and image and container operations to Docker. Each feature returns control to the menu. The VM module supports interactive and configuration inputs. The Dockerfile module collects instructions and checks overwrite consent. The image builder passes the Dockerfile and its parent directory to Docker. Options 7–9 list local images, search Docker Hub and pull a confirmed image.

### Test scope

Windows with Docker Desktop, Linux engine 29.9.2. Options 7–9 ran through the standalone menu. The other entries use team evidence where identified. A pending result means the corresponding end-to-end run has not been verified here.

| ID | Action and input | Expected | Observed result | Evidence / remaining work |
|---|---|---|---|---|
| TC-01 | Interactive VM, Alpine ISO | Disk created and guest boots | Person 2 reports Alpine boot with 2 CPUs, 1024 MB RAM and 10 GB disk | [VM evidence on main](screenshots/tc01_qemu_alpine_live.jpg). Confirm interactive input and repeat at 2048 MB and 20 GB for the guide example. |
| TC-02 | Load config/vm_config.json | VM launches from config | Person 2 reports config parsing. Launch from this file pending | Capture config and boot |
| TC-03 | CPU -2 or missing ISO | Error and menu remains usable | Person 2 reports validation errors in tests. Live menu check pending | Capture rejection and menu |
| TC-04 | Save examples/sample_app/Dockerfile | File matches input | Person 3 confirmed overwrite and verified all four lines | Attach TC-04.png |
| TC-05 | Build demo:v1 | Image listed locally | Person 3 built and listed demo:v1, ID 986b350842cb | Attach TC-05.png |
| TC-06 | Option 4 | Formatted image inventory | Pending | Capture table |
| TC-07 | Option 5 with a running test container | Active container listed | Pending | Capture table |
| TC-08 | Option 6 with disposable test container ID | Container stops and image remains | Pending | Capture before and after |
| TC-09 | Option 7, ubuntu | Matching local repositories or tags | Found ubuntu:latest | Live log below. Capture TC-09.png |
| TC-10 | Option 8, nginx | Matching Docker Hub repositories | 10 matches including nginx | Live log below. Capture TC-10.png |
| TC-11 | Option 9, alpine, latest, y | Image downloaded and listed | Pull succeeded. Docker CLI listed alpine:latest, ID deacde40308b | Live log below. Verify option 4 after integration and capture TC-11.png |

### Verification

[Docker CLI session](evidence/docker-live.txt) · [Unit test results](evidence/docker-unit.txt) · [Person 2 notes on main](person2_vm_section.md)

Run from the repository root.

```sh
python -m unittest discover -s tests -p test_docker.py -v
python modules/dockerhub_manager.py
```

All 14 Docker unit tests passed. They simulate CLI responses to check input validation, matching, cancellation, offline errors, timeout and missing Docker. The separate live session used real Docker commands. For TC-09 ensure ubuntu is already local. For TC-10 and TC-11 ensure Docker Hub is reachable. Check the downloaded image with `docker images alpine`.

### Integration checklist

- Add team architecture and error-handling notes after the shared menu is integrated.
- Run remaining cases on the demo machine. Record failures as observed and document retests.
- Store screenshots under documentation/screenshots and link each row to its screenshot before submission. Text logs supplement screenshot evidence.
