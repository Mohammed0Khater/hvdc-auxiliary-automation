\
# Step-by-Step Implementation Guide (Windows 11)

**Target:** a local-only simulated HVDC auxiliary automation training lab.  
**Recommended pace:** 4–6 weeks part-time.  
**Rule:** complete each exit criterion before moving on.

---

## 0. What you will use and why

| Tool | Purpose | Official source |
|---|---|---|
| OpenPLC Editor v4 | Create IEC 61131-3 PLC program | https://github.com/Autonomy-Logic/openplc-editor/releases |
| OpenPLC Runtime v4 | Execute the PLC program | https://github.com/Autonomy-Logic/openplc-runtime |
| FUXA 1.3.6 | HMI/SCADA visualisation | https://github.com/frangoteam/FUXA |
| Docker Desktop | Run Runtime and FUXA containers | https://www.docker.com/products/docker-desktop/ |
| Python 3.12+ | Run the reference simulation and tests | https://www.python.org/downloads/ |
| Git | Version control | https://git-scm.com/downloads |
| VS Code | Edit code and documents | https://code.visualstudio.com/ |
| Wireshark | Inspect local Modbus TCP traffic | https://www.wireshark.org/download.html |
| diagrams.net | Draw engineering diagrams | https://www.diagrams.net/ |

### Version note (checked 4 December 2026)

- Use the maintained **OpenPLC Editor/Runtime v4** project. The older `thiagoralves/OpenPLC_v3` repository was archived on 4 April 2026; do not use it as the primary new-install path.
- The OpenPLC Editor Releases page showed **v4.4.0** as latest when this guide was prepared. Download the Windows x64 installer from that release page. If a newer stable release appears, use it and record the exact version in `docs/08_HANDOVER_TEMPLATE.md`.
- FUXA's Docker Hub showed tag **1.3.6** as the newest stable tag when this guide was prepared. The Compose file pins `1.3.6`; only change it after checking release notes.
- PyModbus is not needed for the first working milestone. Add it only for the later field-device simulator/communications extension; its API changes across minor releases, so pin and test the exact version when that extension is started.

---

## 1. Prepare Windows

### 1.1 Check your machine

You previously reported a Windows 11 computer with 16 GB RAM, 6 CPU cores and hardware virtualisation enabled. That is adequate for this small local lab if you do not run unnecessary virtual machines at the same time.

Keep at least 20 GB of free disk space for Docker images, Python environments and project files.

### 1.2 Install Git

1. Open https://git-scm.com/downloads.
2. Download Git for Windows.
3. Run the installer. The defaults are acceptable for this project.
4. Open **PowerShell** (not Command Prompt).
5. Run:

   ```powershell
   git --version
   ```

6. Confirm a version number appears.

### 1.3 Install VS Code

1. Open https://code.visualstudio.com/.
2. Download and install the Windows User Installer.
3. Open VS Code.
4. Install the Microsoft **Python** extension and the **Pylance** extension from the Extensions panel.
5. Do not install random PLC extensions; use OpenPLC Editor for PLC programming.

### 1.4 Install Python

1. Open https://www.python.org/downloads/windows/.
2. Install Python 3.12 x64 (or a later version supported by your selected dependency versions).
3. Tick **Add python.exe to PATH** during installation.
4. Open a new PowerShell window.
5. Run:

   ```powershell
   py -3.12 --version
   python --version
   ```

6. If `py -3.12` is not recognised, reopen PowerShell or rerun the Python installer and enable the launcher/PATH options.

### 1.5 Install Docker Desktop

1. Open https://www.docker.com/products/docker-desktop/.
2. Download Docker Desktop for Windows.
3. Select the WSL 2 backend during setup if prompted.
4. Restart Windows if requested.
5. Open Docker Desktop and wait until its status reports that the engine is running.
6. Open PowerShell and run:

   ```powershell
   wsl --status
   docker version
   docker compose version
   ```

7. Both Docker commands must return version information. `docker version` should show both Client and Server sections. If the Server section is missing, Docker Desktop is not running correctly.

Docker Desktop has its own licensing terms. This project uses it for personal educational use; check its current terms for your circumstances.

---

## 2. Create your working copy

Use a short path without unusual characters.

```powershell
New-Item -ItemType Directory -Force C:\Projects | Out-Null
Expand-Archive -Path "$env:USERPROFILE\Downloads\hvdc-auxiliary-automation-starter.zip" -DestinationPath C:\Projects
Set-Location C:\Projects\hvdc-auxiliary-automation-starter
code .
```

If you extracted the ZIP using File Explorer instead, just `cd` into the extracted folder.

Check that these files exist:

```powershell
Get-ChildItem
Get-ChildItem .\engineering
Get-ChildItem .\simulation\src
```

### 2.1 Initialise your own Git repository

The starter is a folder, not a GitHub repository. Create your own history:

```powershell
git init
git add .
git commit -m "Initial auxiliary automation project structure"
```

If Git asks for your identity, set it:

```powershell
git config --global user.name "Your Name"
git config --global user.email "your-email@example.com"
```

Then retry the commit.

---

## 3. Run the first executable milestone (Python pump model)

This stage is intentionally independent of PLC software. It teaches the control sequence and proves the requirements/tests before you add more moving parts.

### 3.1 Create the virtual environment

From the repository root:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\setup_windows.ps1
```

What the script does:

- Creates `.venv` in the project folder.
- Updates pip inside that environment.
- Installs pytest and Ruff from `requirements-dev.txt`.
- It does not activate the environment in the parent PowerShell window; the provided test/demo scripts call the environment Python directly. For interactive work, activate it manually with `\.venv\Scripts\Activate.ps1`.

If PowerShell reports that scripts are disabled, the command above changes the policy only for the current PowerShell process; it does not permanently change the machine-wide policy.

### 3.2 Run unit tests

```powershell
.\scripts\run_tests.ps1
```

Expected: all tests pass. If a test fails, stop here. Read the assertion and inspect `simulation/src/aas_sim/pump_controller.py`.

### 3.3 Run the three scenarios

```powershell
.\scripts\run_demo.ps1
```

The script prints:

1. Normal start: start output becomes true, simulated running feedback arrives after the delay.
2. No-feedback failure: start is requested but feedback never arrives; the timeout latches a start-failed alarm and removes the start output.
3. Equipment unavailable: the pump is faulted/unavailable; the start output remains off.

### 3.4 Understand the model

Open `simulation/src/aas_sim/pump_controller.py`.

Trace the following properties:

- `command`: operator request (STOP, START or RESET).
- `fault_mode`: simulator-only fault selection.
- `start_output`: PLC-like output command.
- `running_feedback`: simulated equipment feedback.
- `start_failed`: latched start failure after timeout.
- `available`: equipment availability.

Do not claim this Python model is a PLC. It is a reference model used to learn and unit-test the intended sequence.

**Exit criterion:** tests pass, the three scenarios print expected states, and you can explain the difference between a start request, output command and running feedback.

---

## 4. Learn OpenPLC Editor v4 and create the first POU

### 4.1 Install the editor

1. Open https://github.com/Autonomy-Logic/openplc-editor/releases.
2. Find the latest stable release (v4.4.0 was latest at the time this guide was checked).
3. Download the Windows x64 `.exe` installer. Do not download the source-code ZIP.
4. Run the installer.
5. Launch **OpenPLC Editor** from the Start menu.

The Editor is the engineering/development environment. The Runtime is a separate service that executes the program.

### 4.2 Create a project

1. In OpenPLC Editor, create a new project.
2. Name it `HVDC_AAS_Lab`.
3. Save it inside the project repository, for example `plc/openplc_project/` if the editor stores project files in a directory. Do not save only in Downloads.
4. Create a program/POU named `MAIN` using Structured Text (ST).
5. Find the variable declaration area and the program body. The editor's UI may differ slightly between releases.

### 4.3 Understand the first program before entering it

Open `plc/MAIN.st`. It is the reference text for the first PLC exercise. It models one pump only.

The command register uses these values:

| Value | Command |
|---:|---|
| 0 | STOP |
| 1 | START |
| 2 | RESET (only accepted when the simulated fault is cleared) |

The fault-injection register uses:

| Value | Simulation fault |
|---:|---|
| 0 | Healthy |
| 1 | Running feedback does not arrive |
| 2 | Equipment unavailable/faulted |

The register names and addresses are defined in `engineering/modbus_register_map.csv`.

### 4.4 Enter variables and logic

Use the variable declaration table/editor to create the variables from the `VAR ... END_VAR` section in `plc/MAIN.st`, including their located addresses. If your editor accepts full ST text, you may paste the full POU source. If it separates declarations from implementation, paste the declarations into the declaration pane and the statements into the body pane.

Key concepts:

- `%QX0.0` is the first output coil used for the start output.
- `%QX0.1` is the running-status output coil.
- `%QX0.2` is equipment fault status.
- `%QX0.3` is latched start-failed status.
- `%QX0.4` is availability status.
- `%QW0` is the command holding register.
- `%QW1` and `%QW2` are scaled process values.
- `%QW3` is the fault-injection command register.

The exact number of mapped points is small and stays within Runtime v4's documented Modbus I/O limits. Runtime v4's current documentation describes a limited Modbus-exposed I/O subset (64 coils/discrete inputs and 32 registers) and notes that `%M` memory is not exposed through Modbus. Do not build a map that assumes unlimited register capacity.

### 4.5 Compile and test in the editor

1. Compile/check the program.
2. Fix syntax errors one at a time.
3. Start the built-in simulator/debugger for the project target where supported.
4. Set `HMI_P101_Command` to 1 and leave fault mode at 0.
5. Observe `P101_StartOutput`, then `P101_RunStatus` after the feedback delay.
6. Set command to 0 and verify the output/status return to stopped.
7. Set fault mode to 1, command 1, and observe the timeout. The start-failed indication should latch and the start output should turn off.
8. Set fault mode back to 0, command 2, and verify the fault latch resets.
9. Set fault mode to 2 and command 1; verify availability is false and the output stays off.

**Important:** the ST program includes an internal simulated process response so it can be demonstrated without physical I/O. This is intentionally a training simulation. In a real design, running feedback, faults and process measurements would normally arrive through configured physical or remote I/O, not be generated by the same logic that commands the motor.

**Exit criterion:** the POU compiles and you can reproduce all four command/fault behaviours in the PLC simulator/debugger.

---

## 5. Start the OpenPLC Runtime v4 and FUXA with Docker

### 5.1 Review the Compose file

The repository contains `compose.yaml`. It starts:

- `openplc-runtime`: OpenPLC Runtime v4, exposed locally on host port 8443 for the Editor and host port 5020 for Modbus TCP.
- `fuxa`: FUXA 1.3.6, exposed locally on host port 1881.

Only localhost bindings are published to Windows. The two containers can communicate over the private Docker Compose network using the service name `openplc-runtime`.

### 5.2 Start both services

From the repository root:

```powershell
docker compose pull
docker compose up -d
docker compose ps
```

Expected: both services show `Up` or `running`.

Inspect logs if needed:

```powershell
docker compose logs --tail 100 openplc-runtime
docker compose logs --tail 100 fuxa
```

Do not try to open `https://localhost:8443` in a browser as though it were a web dashboard. Runtime v4 is headless; the OpenPLC Editor connects to it over its API. FUXA is the web interface at `http://localhost:1881`.

### 5.3 First connection to the runtime

1. Open OpenPLC Editor.
2. Open the runtime/target connection settings.
3. Set host to `localhost` and port to `8443` (the Editor may ask for the runtime target or connection endpoint in its own form).
4. Connect.
5. On first connection, create a runtime user account. Use a strong password and store it privately; do not commit it to Git.
6. Record only that an account was created in your private notes; never put credentials in README or screenshots.
7. Upload/transfer the compiled project to Runtime v4.
8. Start the PLC program.
9. Use the Editor's live debugger to confirm the variables are changing.

If the Editor cannot connect, check `docker compose ps`, runtime logs and whether host port 8443 is already used.

### 5.4 Stop and restart services

```powershell
docker compose stop
docker compose start
```

To stop and remove containers but keep named volumes and the FUXA bind-mounted data folders:

```powershell
docker compose down
```

Do not use `docker compose down -v` unless you intend to delete the named Runtime data volume.

---

## 6. Configure the PLC Modbus TCP server

This step uses the Runtime v4 communications configuration. Follow the current OpenPLC documentation because menus/labels can change.

1. Open the PLC project in OpenPLC Editor.
2. In the project tree, click the `+` control.
3. Choose **Server**, then **Modbus/TCP**.
4. Name it `aas_scada_server`.
5. Open its configuration panel.
6. Enable the server.
7. Set network interface to `0.0.0.0` inside the container/runtime.
8. Set TCP port to `5020` (the Compose file publishes this port locally).
9. Configure the buffer mapping for the mapped PLC variables using the register map:
   - Coils start at address 0 and expose QX bits 0–4.
   - Holding registers start at address 0 and expose QW words 0–3.
10. Save the project, compile if required, and upload/transfer the updated project to Runtime v4.
11. Restart the PLC/runtime if the editor requires it.

The Editor's current Modbus guide states that Runtime v4 maps Modbus coils to `%QX`, discrete inputs to `%IX`, input registers to `%IW`, and holding registers to `%QW`. It also documents the smaller runtime-v4 mapping limit. Use the project's zero-based map, not a 40001 reference number typed as a zero-based offset.

**Do not open port 5020 to the internet or your office/utility LAN.** It is bound to localhost on the Windows host for this lab.

**Exit criterion:** the runtime is running, the server is enabled, and the server is configured for host port 5020. The next FUXA stage will prove the connection.

---

## 7. Configure FUXA and build your first operator screen

### 7.1 Open FUXA

1. Confirm `docker compose ps` shows FUXA running.
2. Open Chrome or Edge.
3. Navigate to `http://localhost:1881`.
4. The FUXA editor is normally at `/editor`; the operator view is normally at `/home`.

### 7.2 Create a Modbus TCP device

1. In FUXA Editor, open device configuration.
2. Add a device.
3. Select **Modbus TCP**.
4. Name it `OpenPLC_AAS`.
5. Host/IP: `openplc-runtime` (the Docker Compose service name).
6. Port: `5020`.
7. Unit/Slave ID: `1` unless your Runtime server configuration requires a different ID.
8. Set a reasonable polling interval (e.g. 1000 ms for this training screen).
9. Save and test the connection.

If FUXA cannot resolve `openplc-runtime`, confirm both containers belong to the same Compose project/network. Do not change the host to `localhost` inside FUXA: inside the FUXA container, localhost means the FUXA container itself.

### 7.3 Create tags

Use `scada/FUXA_SETUP.md` and `engineering/modbus_register_map.csv`.

Create these tags:

- `P101_START_OUTPUT` – coil 0, read-only display.
- `P101_RUNNING` – coil 1, read-only display.
- `P101_EQUIPMENT_FAULT` – coil 2, read-only display.
- `P101_START_FAILED` – coil 3, read-only display.
- `P101_AVAILABLE` – coil 4, read-only display.
- `P101_COMMAND` – holding register 0, read/write command widget.
- `CW_FLOW_X10` – holding register 1, read-only display; divide by 10 to show m³/h.
- `CW_OUTLET_TEMP_X10` – holding register 2, read-only display; divide by 10 to show °C.
- `P101_FAULT_MODE` – holding register 3, read/write simulation-only selector.

If FUXA's UI asks for address offset, enter the zero-based address as listed. Some clients label the area as `Coil`, `Holding Register`, etc.; select the matching Modbus area rather than typing 00001/40001 as the address.

### 7.4 Create the first screen

Create a view named `Cooling_Pump_Test`.

Add:

- Title: `HVDC AAS – Cooling Pump Test`.
- A status indicator bound to `P101_RUNNING`.
- A status indicator bound to `P101_AVAILABLE`.
- A fault indicator bound to `P101_EQUIPMENT_FAULT`.
- A start-failed indicator bound to `P101_START_FAILED`.
- A numeric display for `CW_FLOW_X10` (scale by 0.1).
- A numeric display for `CW_OUTLET_TEMP_X10` (scale by 0.1).
- A command selector with values 0=STOP, 1=START, 2=RESET, bound to `P101_COMMAND`.
- A simulation-only fault selector with values 0=Healthy, 1=No feedback, 2=Unavailable, bound to `P101_FAULT_MODE`.

Use visible text as well as colours. Make the screen clearly say **SIMULATION ONLY**.

### 7.5 Prove the end-to-end pump demonstration

1. Confirm the PLC is running in Runtime v4.
2. In FUXA, set fault mode 0.
3. Set command 1.
4. Confirm start output and running state appear.
5. Set command 0 and confirm stopped state.
6. Set fault mode 1 and command 1.
7. Wait for the configured start timeout; confirm `P101_START_FAILED` activates and start output drops.
8. Set fault mode 0 and command 2 to reset.
9. Set fault mode 2 and command 1; confirm unavailable status and no start output.
10. Capture screenshots and record observations in the FAT sheet.

**Exit criterion:** FUXA reads PLC status and writes the command/fault simulation registers; the PLC logic—not FUXA—decides whether the pump start output is allowed.

---

## 8. Expand from one pump to the full auxiliary plant

Only after the first pump is connected end-to-end, expand the project in this order:

### 8.1 Cooling duty/standby pair

1. Add P-102 variables and tags.
2. Define P-101 as duty and P-102 as standby.
3. Add a standby-available permissive.
4. On P-101 failure, remove its command and request P-102 only if P-102 is available and remote/automatic conditions permit.
5. Wait for P-102 running feedback.
6. If P-102 fails, alarm `COOLING_UNAVAILABLE`.
7. Add tests for: primary failure/secondary starts, secondary unavailable, both pumps failed, and failure to receive standby feedback.

### 8.2 Ventilation

1. Add FAN-201 and FAN-202.
2. Add room-temperature value and high-temperature threshold.
3. Define automatic start/stop hysteresis (e.g. start at 30 °C, stop below 28 °C for the training model).
4. Add running feedback and failure timeout.
5. Add standby fan request and tests.

The example temperatures are invented for the lab, not equipment specifications.

### 8.3 AC auxiliary supply

1. Add normal and backup supply healthy signals.
2. Add simulated voltage values.
3. Define which source is preferred.
4. Simulate a normal-source failure.
5. Permit a transfer request only if the backup source is healthy.
6. Simulate transfer feedback and timeout.
7. Do not implement real breaker controls or electrical protection.

### 8.4 DC auxiliary supply

1. Add battery voltage and charger status.
2. Scale the simulated voltage consistently.
3. Add low-voltage and charger-failure alarms.
4. Test alarm activation, restoration and acknowledgement.

### 8.5 Fire and water interfaces

1. Add read-only external indications for fire alarm and fire-system fault.
2. Add water-leak indication.
3. Display and alarm these inputs.
4. Do not implement fire suppression or treat the training logic as a fire safety system.

---

## 9. Add OPC UA (after Modbus works)

OPC UA is an extension, not a prerequisite for the first HMI demonstration.

1. Add `asyncua` to the Python virtual environment using `pip install asyncua`.
2. Create a Python OPC UA server with namespace `urn:hvdc:aas:lab`.
3. Expose read-only telemetry nodes such as `Cooling/Flow`, `Cooling/OutletTemperature`, `Cooling/P101/Running` and `Alarms/CoolingUnavailable`.
4. Start with a localhost-only endpoint such as `opc.tcp://127.0.0.1:4840/aas/`.
5. Connect an OPC UA test client and browse the nodes.
6. Then configure FUXA to read the endpoint if supported by the installed FUXA build.
7. Add certificate trust and secure endpoint configuration as a separate exercise.

Do not expose the endpoint to any external network. Do not store private keys or passwords in Git.

---

## 10. Network inspection with Wireshark

1. Install Wireshark from https://www.wireshark.org/download.html.
2. Start a capture on the active loopback/adapter interface. On Windows, loopback capture may require Npcap loopback support; if localhost traffic is not visible, use the `Npcap Loopback Adapter`.
3. Apply display filter `tcp.port == 5020`.
4. Operate the FUXA command selector and observe Modbus TCP request/response traffic.
5. Stop the capture and save it under `reports/pcap/` only if the capture contains no credentials or private information.
6. Document one request and response in `docs/05_COMMUNICATION_DESIGN.md`.

---

## 11. FAT, defects, regression and SAT

1. Read `docs/06_FAT_PROCEDURE.md`.
2. Run each test only after its prerequisites exist.
3. Fill actual results; never pre-mark a test as passed.
4. On a failure, create a row in `reports/defect_register.csv`.
5. Correct the cause and rerun the failed test.
6. Rerun the regression suite.
7. Follow `docs/07_SAT_PROCEDURE.md` for the local site-simulation checks.
8. Save screenshots/logs in `reports/evidence/`.

The report should distinguish Python unit tests, PLC simulation tests, Modbus integration tests, and visual FUXA checks. A passing Python unit test alone does not prove that a PLC runtime or HMI integration passed.

---

## 12. GitHub publication

1. Create a new **public** repository on GitHub named `hvdc-auxiliary-automation` (do not upload passwords, Docker secrets, private keys or machine-specific files).
2. In PowerShell, from the project folder:

   ```powershell
   git add .
   git commit -m "Build first pump control and engineering documents"
   git branch -M main
   git remote add origin https://github.com/YOUR-USERNAME/hvdc-auxiliary-automation.git
   git push -u origin main
   ```

3. Replace `YOUR-USERNAME` with your GitHub username.
4. Add a README screenshot only after the screen works.
5. Add a short demo video/GIF only after you have a functional end-to-end demonstration.
6. Keep the README's implementation-status table honest.

---

## Troubleshooting checklist

### Python command not found

Reinstall Python and enable PATH, then open a fresh PowerShell window. Check `py -3.12 --version`.

### Virtual environment will not activate

Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in the current PowerShell session and retry the setup script.

### Docker has no server section

Start Docker Desktop, wait for the engine to be ready, then rerun `docker version`.

### Port already allocated

Check:

```powershell
Get-NetTCPConnection -LocalPort 1881,5020,8443 -ErrorAction SilentlyContinue
```

Stop the conflicting local service or change both the Compose published port and the relevant FUXA/PLC endpoint consistently.

### Runtime container exits

Check:

```powershell
docker compose logs --tail 200 openplc-runtime
```

Confirm Docker is using Linux containers and that the required container capabilities are accepted by Docker Desktop.

### OpenPLC Editor cannot connect

- Check runtime container is running.
- Check host port 8443 is published.
- Connect to `localhost:8443` from the Editor, not a browser.
- Use the runtime username/password you created on first connection.

### FUXA cannot read tags

- Verify PLC is running.
- Verify Modbus server is enabled and configured in the OpenPLC project.
- Verify server port matches 5020.
- From FUXA container, use hostname `openplc-runtime`, not `localhost`.
- Recheck zero-based addresses and data area (coil vs holding register).
- Inspect container logs and Wireshark traffic.

### FUXA project disappeared after container recreation

The Compose file mounts persistent directories under `deploy/`. Do not delete them. Ensure the volume paths are still present.

---

## Project completion definition

The core project is complete only when:

- The PLC project compiles and runs in OpenPLC Runtime v4.
- FUXA reads live PLC state and sends commands through Modbus TCP.
- PLC logic enforces the pump permissives and failure timeout.
- Normal start/stop, feedback timeout, equipment-unavailable and reset scenarios are demonstrated.
- The engineering register and FDS describe the tested configuration.
- FAT results contain actual observed evidence.
- All claims in the README match the actual implementation.
