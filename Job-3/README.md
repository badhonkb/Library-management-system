# Job 3 Book Catalog

## ১. এক পাতার SRS

`Book_Management_SRS.pdf`-এ ব্যবহারকারী, ফিচার, দুই টেবিলের field ও key এবং application flow diagram আছে।

## ২. প্রজেক্ট ফোল্ডার ও virtual environment

ZIP ফাইলটা `Downloads`-এ থাকলে VS Code-এর PowerShell টার্মিনালে চালাও। আগে extract করে থাকলে, `pyproject.toml` যে ফোল্ডারে আছে সেই ফোল্ডারে টার্মিনাল খুলে `py -3 -m venv` কমান্ড থেকে শুরু করো। Python 3.10 বা পরের সংস্করণ লাগবে।

```powershell
cd "$env:USERPROFILE\Downloads"
Expand-Archive -LiteralPath ".\Job_3_Badhon_1005.zip" -DestinationPath .
cd ".\Job_3_Badhon_1005"
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install "Flask[dotenv]>=3.1,<4" "Flask-WTF>=1.2,<2" "mysql-connector-python>=9.2,<10"
```

## ৩. Git পরিচয়, commit ও remote

প্রজেক্ট ফোল্ডারে নিজের Git নাম ও ইমেইল সেট করো। ZIP-এ SRS থেকে শুরু করে প্রধান ধাপগুলোর commit history আছে। পরের commit-গুলোতে তোমার সেট করা পরিচয় ব্যবহার হবে।

```powershell
git config --local user.name "Badhon"
git config --local user.email "YOUR_GIT_EMAIL"
git log --reverse --oneline
```

অনলাইন repository-তে জমা দিতে নিজের খালি GitHub repository-র URL বসিয়ে push করো। `pull` দিয়ে repository-র branch-এর সঙ্গে মিলিয়ে নাও।

```powershell
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
git pull --ff-only origin main
```

## ৪. MySQL এবং টেবিলের সম্পর্ক

MySQL Community Server 8.4 চালু রাখো। `users.id` হলো primary key, আর `books.added_by` সেই key-কে reference করে। `users.password_hash`-এ login password-এর hash থাকে। [MySQL-এর Windows ইনস্টলেশন গাইড](https://dev.mysql.com/doc/refman/8.4/en/windows-installation.html)

```powershell
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
notepad .env
```

`.env`-এ `MYSQL_PASSWORD=`-এর পরে MySQL-এর পাসওয়ার্ড বসাও। টার্মিনালে পাওয়া কোড `SECRET_KEY=`-এর পরে বসিয়ে Save করো। MySQL-এর user বা port আলাদা হলে `MYSQL_USER` ও `MYSQL_PORT` বদলাও। Git-এ `.env` বাদ দেওয়া আছে।

## ৫. অ্যাপের SQL schema দিয়ে ডেটাবেস তৈরি

প্রজেক্ট ফোল্ডার থেকে এই কমান্ড চালাও। এটি `book_manager/schema.sql` পড়ে `job3_books` ডেটাবেস এবং `users` ও `books` টেবিল তৈরি করবে। পরে আবার চালালেও আগের রেকর্ড থাকবে। MySQL user-এর database ও table তৈরির অনুমতি লাগবে।

```powershell
.\.venv\Scripts\python.exe -m flask --app book_manager init-db
```

`Access denied` দেখালে `.env`-এর MySQL username ও password মেলাও। `Can't connect` দেখালে MySQL service ও port চেক করো।

## ৬. Data Access Object

`book_manager/dao.py`-এর `SchemaDAO` SQL schema চালায়, `UserDAO` ব্যবহারকারীর তথ্য নেয় এবং `BookDAO` বইয়ের query চালায়। Flask route-গুলো এই ক্লাসগুলোর method ডাকে।

## ৭. Application factory ও Blueprints

`book_manager/__init__.py`-এর `create_app()` application তৈরি করে। `auth.py`-এর Blueprint Register, Login ও Logout পরিচালনা করে। `books.py`-এর Blueprint বইয়ের পেজগুলো পরিচালনা করে।

## ৮. লগইন যাচাই

লগইন ছাড়া `/books/`, `/books/add` বা বইয়ের অন্য কোনো পেজ খুললে অ্যাপ login page-এ পাঠায়।

## ৯. বইয়ের SCRUD

| কাজ | অ্যাপে যা দেখাবে |
| --- | --- |
| Search | Title বা Author দিয়ে বই খোঁজা |
| Create | Title, Description, Number of pages, Author ও Quantity দিয়ে বই যোগ |
| Retrieve | সব বইয়ের তালিকা ও **Added by** কলামে যে ব্যবহারকারী যোগ করেছে তার নাম |
| Update | Edit দিয়ে তথ্য পরিবর্তন |
| Delete | Delete দিয়ে নিশ্চিত করে বই মোছা |

## ১০. ফলাফল ও ভুল ইনপুটের বার্তা

Register সফল হলে confirmation দেখাবে। একই username আবার দিলে duplicate বার্তা দেখাবে। ভুল পাসওয়ার্ডে login error দেখাবে। Title বা Author ফাঁকা, Pages `0` বা Quantity `-1` দিলে সংশ্লিষ্ট field-এ ভুল দেখাবে। কোনো বই না মিললে সার্চের বার্তা দেখা যাবে। বই যোগ, সম্পাদনা ও মোছার পর confirmation দেখাবে।

## ১১. সাধারণ Flask template

`book_manager/templates/base.html` থেকে সব পেজের সাধারণ layout আসে। লগইন করার পর হেডারে username এবং **Log out** দেখা যায়।

## ১২. প্যাকেজ ইনস্টল, লোকাল সার্ভার ও ডেমো

প্রজেক্ট ফোল্ডারে `pip install .` চালাও। এরপর parent ফোল্ডারে গিয়ে এই একই virtual environment থেকে Flask চালাও। এতে Python ইনস্টল করা package থেকে অ্যাপ চালাবে এবং প্রজেক্টের `.env` ব্যবহার করবে।

```powershell
.\.venv\Scripts\python.exe -m pip install .
$job3Project = (Get-Location).Path
cd ..
& "$job3Project\.venv\Scripts\python.exe" -m flask --env-file "$job3Project\.env" --app book_manager run
```

টার্মিনাল খোলা রেখে ব্রাউজারে অ্যাপ দেখাও। [http://127.0.0.1:5000](http://127.0.0.1:5000)

1. লগইনের আগে `/books/` খুলে Redirect দেখাও।
2. Register করো, একই username দিয়ে আবার চেষ্টা করো, ভুল পাসওয়ার্ড দিয়ে login চেষ্টা করো। তারপর সঠিক পাসওয়ার্ড দিয়ে Login করো।
3. Title ও Author ফাঁকা, Pages `0` এবং Quantity `-1` দিয়ে ফর্ম জমা দাও। চারটির ভুল বার্তা দেখাও।
4. `Python Basics` নামে `Mina Rahman`-এর বই যোগ করো। পৃষ্ঠা `120`, পরিমাণ `2` এবং একটি description দাও। তালিকায় **Added by** দেখাও।
5. `Python` ও `Rahman` দিয়ে আলাদা সার্চ করো। `NoSuchBook` দিয়ে no-result message দেখাও।
6. Quantity `3` করে Save করো। তারপর বইটি Delete করো এবং Log out করো।
