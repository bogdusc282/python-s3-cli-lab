## Python S3 CLI Lab

This small project is designed for students who are **new to AWS**.  
It shows, step by step, how to:

- **Create** an S3 bucket
- **Upload** a file
- **List/access/download** files
- **Delete** a file
- **Delete** the bucket

All actions are done from a **Python command-line script** using the official AWS SDK (`boto3`).

> This is an independent educational project. It is not affiliated with, endorsed by, or sponsored by Amazon Web Services (AWS).

---

## 1. Prerequisites

- **Python 3.9+** installed
- A basic terminal / command prompt
- An **AWS account** (you can use the free tier)

You do **not** need any prior AWS experience. Follow the steps below carefully.

---

## 2. Creating an AWS Account

If you already have an AWS account, you can skip this section.

1. Go to the AWS home page: search for `AWS Free Tier` in your browser and open the official Amazon link.
2. Click **Create a Free Account**.
3. Follow the registration steps:
   - Provide your email, password, and account name.
   - Provide a phone number and verify it.
   - Provide a credit/debit card for identity verification.
   - Choose the **Free Tier** / basic support plan.
4. When finished, you can log into the **AWS Management Console** at `https://console.aws.amazon.com`.

---

## 3. Setting Up a Billing Alarm (Very Important)

Before creating any S3 buckets, set up a **billing alarm** so you are notified if monthly costs exceed a small amount (for example **10 EUR** or equivalent in your currency).

AWS billing is in **USD**, but you can approximate 10 EUR (for example set an alarm around **\$10–\$12 USD** depending on exchange rates).

### 3.1 Enable Billing Alerts

1. While logged in to the **AWS Management Console**, click your **account name** (top-right), then click **Billing & Cost Management** (or search for **Billing** in the search bar).
2. In the left menu, look for **Billing preferences** (or **Budgets & alerts**, depending on the UI version).
3. Make sure **Receive CloudWatch billing alerts** (or similar wording) is **enabled**.
4. Save your changes.

### 3.2 Create a Budget With an Email Alert (Recommended for Students)

The UI for budgets changes occasionally, but the steps are always similar:

1. In the **Billing & Cost Management** area, find and open **Budgets**.
2. Click **Create budget**.
3. Choose **Cost budget**.
4. Scope:
   - **Budget type**: `Cost`
   - **Period**: `Monthly`
   - **Budget renewal type**: `Auto-renew`
5. Set the **budget amount**:
   - In the **Amount** field, type a value close to **10 EUR** in **USD**, for example:
     - **10** (for \$10 USD) or
     - **12** (for \$12 USD) if you want a bit of extra safety margin.
6. Continue to the **Configure alerts** section:
   - Add an alert for **Actual cost**.
   - Set **threshold** to around **80–90%** of your budget (for example 80% of \$10 = \$8).
   - Enter your **email address** where you want to receive the alert.
7. Review and create the budget.

When your AWS charges for the month cross that threshold, you will receive an **email**.

> This is a safety net: if you forget to delete resources, you will get a warning and can clean up.

---

## 4. Creating an IAM User with Programmatic Access

For this project, we do **not** use your root account credentials directly.  
Instead, we create a **student IAM user** with limited permissions.

1. Sign in to the **AWS Management Console**.
2. In the search bar at the top, type **IAM** and open the **IAM** service.
3. In the left menu, click **Users**.
4. Click the **Create user** button.
5. Choose a user name, for example: `s3-student`.
6. On the same page, check the option to **Provide user access to the AWS Management Console** *only if needed*. For this project we mainly need **programmatic access**:
   - Make sure **"Access key - Programmatic access"** (or equivalent wording) is enabled. The exact UI may change slightly over time.
7. For **Permissions**, choose:
   - **Attach policies directly**, then search for and select:
     - `AmazonS3FullAccess` (for simple learning; for real projects use more restrictive policies).
8. Skip tags (optional) and proceed to review.
9. Click **Create user**.
10. At the end, you should see an **Access key ID** and **Secret access key**.

**Important:**

- **Download** the `.csv` file or copy the keys into a safe place.
- You will **not** be able to see the secret access key again later.
- **Never commit these keys to GitHub** or share them publicly.

---

## 5. Installing the AWS CLI (Recommended)

The AWS CLI is not strictly required, but it makes configuring credentials easier.

1. In your browser, search for `AWS CLI install` and open the official Amazon documentation.
2. Follow the instructions for your operating system (Windows, macOS, or Linux).
3. After installing, open a new terminal and run:

```bash
aws --version
```

You should see a version number printed (for example `aws-cli/2.x.x`).

---

## 6. Configuring AWS Credentials

There are two common ways to provide credentials to the Python script.  
**Choose ONE** of the following methods.

### Option A: Using `aws configure` (recommended)

1. Open a terminal.
2. Run:

```bash
aws configure
```

3. When prompted, enter:
   - **AWS Access Key ID**: (from the IAM user you created)
   - **AWS Secret Access Key**: (from the IAM user you created)
   - **Default region name**: for example `us-east-1` or `eu-central-1`
   - **Default output format**: you can leave this empty or type `json`

The AWS CLI saves your credentials in files under your home directory, and `boto3` (the Python SDK) will automatically use them.

### Option B: Using Environment Variables

If you do **not** want to use the AWS CLI, you can set environment variables in your terminal instead:

```bash
export AWS_ACCESS_KEY_ID="YOUR_ACCESS_KEY_ID"
export AWS_SECRET_ACCESS_KEY="YOUR_SECRET_ACCESS_KEY"
export AWS_DEFAULT_REGION="YOUR_REGION"   # e.g. us-east-1
```

On Windows PowerShell:

```powershell
$env:AWS_ACCESS_KEY_ID="YOUR_ACCESS_KEY_ID"
$env:AWS_SECRET_ACCESS_KEY="YOUR_SECRET_ACCESS_KEY"
$env:AWS_DEFAULT_REGION="YOUR_REGION"
```

Again: **Never commit these values into any file** that goes to GitHub.

---

## 7. Setting Up the Project Locally

Clone or download this project from GitHub, then:

```bash
git clone https://github.com/bogdusc282/python-s3-cli-lab.git
cd python-s3-cli-lab
python -m venv .venv
source .venv/bin/activate  # On Windows use: .venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

**Linux:** If the shell says `python` was not found, use `python3` instead (for example `python3 -m venv .venv` and `python3 s3_cli.py -h`). On Debian/Ubuntu you can also install `python-is-python3` so `python` works. After activating the virtual environment, `pip` and the `python` inside `.venv` are usually correct either way.

**Debian / Ubuntu (venv failed or `ensurepip is not available`):** Install the venv package for your Python version, then recreate the environment:

```bash
sudo apt update
sudo apt install python3-venv
# If apt suggests a specific version (e.g. python3.12-venv), install that name instead.
```

If a previous `python3 -m venv .venv` failed, remove the broken folder and try again:

```bash
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

Do **not** use `pip install` on the system Python without a venv on recent Debian/Ubuntu; you may see `externally-managed-environment` (PEP 668). A working `.venv` avoids that.

You should now have all Python dependencies installed, including `boto3`.

---

## 8. Using the S3 CLI Script

The main script is called `s3_cli.py`.  
You can always see help by running:

```bash
python s3_cli.py -h
```

You will see multiple **subcommands**:

- `create-bucket`
- `upload-file`
- `list-files`
- `download-file`
- `delete-file`
- `delete-bucket`

Each subcommand also has its own help.  
For example:

```bash
python s3_cli.py create-bucket -h
```

### 7.1 Create an S3 Bucket

Bucket names in S3 **must be globally unique** across all AWS customers.
Pick a name like:

- `my-s3-demo-<your-name>-<random-number>`
  - Example: `my-s3-demo-alex-12345`

Create the bucket:

```bash
python s3_cli.py create-bucket my-s3-demo-alex-12345 --region us-east-1
```

Notes:

- If you omit `--region`, the default region from your AWS configuration is used.
- In some regions (such as `us-east-1`), AWS treats bucket creation slightly differently, but the script handles this for you.

If it works, you should see:

> Bucket 'my-s3-demo-alex-12345' created successfully.

### 7.2 Upload a File

First, create a small test file in the project directory:

```bash
echo "Hello from S3 demo!" > test-file.txt
```

Now upload it to your bucket:

```bash
python s3_cli.py upload-file my-s3-demo-alex-12345 test-file.txt
```

You can also choose a **different key name** in S3:

```bash
python s3_cli.py upload-file my-s3-demo-alex-12345 test-file.txt --key hello.txt
```

### 7.3 List Files in the Bucket

```bash
python s3_cli.py list-files my-s3-demo-alex-12345
```

You should see your uploaded object(s) listed with their keys and sizes.

### 7.4 Download a File

To download an object from S3 back to your computer:

```bash
python s3_cli.py download-file my-s3-demo-alex-12345 hello.txt downloaded-hello.txt
```

or, to download into a directory:

```bash
mkdir downloads
python s3_cli.py download-file my-s3-demo-alex-12345 hello.txt downloads
```

### 7.5 Delete a File

```bash
python s3_cli.py delete-file my-s3-demo-alex-12345 hello.txt
```

This removes the object from your bucket.

### 7.6 Delete the Bucket

S3 does not allow you to delete a bucket that still has objects inside it.

If your bucket is already empty:

```bash
python s3_cli.py delete-bucket my-s3-demo-alex-12345
```

If you want to **force delete** (empty bucket and delete it):

```bash
python s3_cli.py delete-bucket my-s3-demo-alex-12345 --force
```

Use `--force` with care; it will delete **all** objects in the bucket.

---

## 9. Common Problems and Tips

- **Incorrect credentials**: If you see errors that mention authentication, double-check your access key, secret key, and region.
- **Bucket name already in use**: Try another unique bucket name if AWS says the name is already taken.
- **Region mismatch**: If you created a bucket in one region but try to access it with a client configured for a different region, you may see errors. Use the same region consistently.
- **Do not hard-code keys**: Never put your AWS keys directly into `s3_cli.py` or any other file in the repository.

---

## 10. For Instructors

- Students can fork or clone this repository and follow the README.
- You can turn the steps into a lab:
  1. Create IAM user
  2. Configure credentials
  3. Create unique bucket
  4. Upload, list, download, and delete a file
  5. Clean up by deleting the bucket
- You may want to provide them with a **limited IAM policy** instead of full S3 access for real courses.

---

## Annex A – Changing the Root Account Email Address

Sometimes you may want to change the **root account email address** used for your AWS account (for example, if you used a personal email but want to switch to a school email).

**Important notes:**

- Only the **root user** can change the root account email.
- You should always keep this email address **accessible and secure**, because AWS uses it for important notifications and account recovery.

### A.1 Prepare the New Email

Before starting:

- Make sure you have access to the **new email inbox** (you will receive a confirmation email there).
- Decide which email you want to use as your **permanent AWS root email**.

### A.2 Sign In as the Root User

1. Go to the AWS sign-in page (search for `AWS console` and open the official link).
2. Choose the option to **Sign in as root user** (not IAM user).
3. Enter your **current root email address**, then your password.

### A.3 Change the Root Email in Account Settings

1. After signing in, click your **account name** (top-right), then click **Account** or **Account settings** (the exact wording may vary).
2. On the **Account settings** page, look for the **Account settings** or **Contact information** section where your **email address** is shown.
3. Click **Edit** next to the email address.
4. Enter the **new email address** you want to use.
5. Save or confirm the change.

AWS will usually send a **verification email** to the new address:

1. Open your new email inbox.
2. Find the message from AWS and follow the **verification link**.
3. After verification, the new email is now your **root account email**.

### A.4 Update Your Records

- Write down or securely store:
  - Your **new root email**
  - Where you keep your **password** (for example a password manager)
- If you use multi-factor authentication (MFA), make sure you still have access to your MFA device / app.

> For normal daily AWS usage (like this S3 project), use an **IAM user** (such as `s3-student`) and keep the root account only for **account-level tasks** such as billing and email changes.


