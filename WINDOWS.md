# Windows: run the course in WSL2

The course was recorded on macOS. On Windows, run everything inside **WSL2 with Ubuntu**. Then every command in the videos, the articles and each `SECTION.md` works exactly as shown, with nothing to translate.

**One rule:** open the Ubuntu terminal and stay there. Do not mix PowerShell, Git Bash and WSL, because each one keeps its own tools, files and AWS login.

You need Windows 10 version 2004 (build 19041) or later, or Windows 11.

## 1. Install WSL2 and Ubuntu (once)

Open **PowerShell as administrator** (right-click, *Run as administrator*):

```powershell
wsl --install
```

Restart Windows. Open **Ubuntu** from the Start menu and choose a Linux user name and password. (Already have an older Ubuntu? Check with `lsb_release -r`. The app needs 24.04 or newer.) From here on, every command runs in this Ubuntu terminal.

## 2. Install the tools inside Ubuntu

```bash
sudo apt update && sudo apt install -y git jq unzip curl build-essential
```

**Node.js 22**, with nvm:

```bash
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.42.0/install.sh | bash
```

Close and reopen the Ubuntu terminal, then:

```bash
nvm install 22
```

**uv** (runs ReviewBot; it installs Python for you):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**AWS CLI v2:**

```bash
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install
```

On an ARM PC (for example a Snapdragon laptop), use `awscli-exe-linux-aarch64.zip` in the first line instead.

Then log in to your AWS account here, the way you normally do (for example `aws configure`, or `aws configure sso`). WSL does not see the AWS login you may have on the Windows side.

**Claude Code**, installed and started inside Ubuntu, not from PowerShell:

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

**Terraform**, only if you deploy to AWS yourself in the last section:

```bash
wget -O - https://apt.releases.hashicorp.com/gpg | sudo gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com $(grep -oP '(?<=UBUNTU_CODENAME=).*' /etc/os-release || lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/hashicorp.list
sudo apt update && sudo apt install terraform
```

Close and reopen the terminal once more, then check everything:

```bash
git --version && node --version && uv --version && aws --version && jq --version && claude --version
```

## 3. Clone the repo into your Linux home folder

```bash
cd ~
git clone https://github.com/pravinmishraaws/ai-fde-reviewbot.git
cd ai-fde-reviewbot
git switch 00-client-app
```

Keep the project in `~`, not under `/mnt/c/...`. Microsoft recommends the Linux file system for speed: on `/mnt/c`, `npm install` and the app's dev server are much slower.

## 4. Open the app in your Windows browser

Servers started in Ubuntu are reachable from Windows at `localhost`, so <http://localhost:3000> works in Edge or Chrome as in the videos.

To edit files, VS Code with the **WSL** extension opens the folder from Ubuntu: run `code .` in the repo.

## If something fails

| You see | Fix |
|---|---|
| `nvm: command not found`, or `uv` / `claude` not found | Close and reopen the Ubuntu terminal. |
| `bash\r: No such file or directory` or `$'\r': command not found` | The repo was cloned on the Windows side. Clone it again inside Ubuntu (step 3). |
| `npm install` or the app is very slow | The project is under `/mnt/c`. Clone it into `~` instead. |
| `Unable to locate credentials` | Log in to the AWS CLI inside Ubuntu (step 2). |
| A hook says `jq is not installed` | `sudo apt install -y jq` |

Still stuck? Post in the course Q&A with the command you ran and the error you saw.
