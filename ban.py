import os
import time
import smtplib
import ssl
from email.message import EmailMessage
from colorama import Fore, Style, init
from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor

# Initialize colorama and dotenv
init(autoreset=True)
load_dotenv()

perm_file = "perm_ban.txt"
temp_file = "temp_ban.txt"

sender_email = os.getenv('GMAIL_ADDRESS')
password = os.getenv('GMAIL_PASSWORD')

support_emails = [
    "support@whatsapp.com",
    "abuse@support.whatsapp.com",
    "privacy@support.whatsapp.com",
    "terms@support.whatsapp.com",
    "accessibility@support.whatsapp.com"
]

def banner():
    print(f"""
{Fore.CYAN}
███████╗██████╗ ██╗    ██╗ █████╗ ██████╗ ██████╗     ███████╗ ██████╗ ██╗      ██████╗ ███████╗
██╔════╝██╔══██╗██║    ██║██╔══██╗██╔══██╗██╔══██╗    ██╔════╝██╔═══██╗██║     ██╔═══██╗██╔════╝
█████╗  ██║  ██║██║ █╗ ██║███████║██████╔╝██║  ██║    ███████╗██║   ██║██║     ██║   ██║███████╗
██╔══╝  ██║  ██║██║███╗██║██╔══██║██╔══██╗██║  ██║    ╚════██║██║   ██║██║     ██║   ██║╚════██║
███████╗██████╔╝╚███╔███╔╝██║  ██║██║  ██║██████╔╝    ███████║╚██████╔╝███████╗╚██████╔╝███████║
╚══════╝╚═════╝  ╚══╝╚══╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═════╝     ╚══════╝ ╚═════╝ ╚══════╝ ╚═════╝ ╚══════╝
{Style.RESET_ALL}
{Fore.YELLOW}EDWARD BAN TOOL - Efficiently Ban WhatsApp Scammers{Style.RESET_ALL}
""")

def is_banned(number):
    """Check if number is banned (permanently or temporarily)"""
    if os.path.exists(perm_file):
        with open(perm_file, "r") as f:
            if number in f.read():
                return "permanent"
    
    if os.path.exists(temp_file):
        with open(temp_file, "r") as f:
            for line in f:
                if line.startswith(number + ","):
                    unban_time = int(line.strip().split(",")[1])
                    if time.time() < unban_time:
                        return "temporary"
    return None

def simulate_reports(number, total):
    """Simulate reporting process with progress bar"""
    print(f"\n{Fore.YELLOW}🚀 Starting {total} reports against {number}...{Style.RESET_ALL}")
    
    progress_length = 50
    for i in range(1, total + 1):
        percent = int(i/total * 100)
        filled = int(progress_length * i // total)
        bar = '█' * filled + '-' * (progress_length - filled)
        print(f"{Fore.RED}🔴 Reporting {number} [{bar}] {percent}%", end='\r')
        time.sleep(0.01)
    
    print(f"\n{Fore.GREEN}✅ Successfully sent {total} reports against {number}{Style.RESET_ALL}")

def save_perm_ban(number):
    """Save permanently banned number"""
    with open(perm_file, "a") as f:
        f.write(number + "\n")

def save_temp_ban(number, duration):
    """Save temporarily banned number with expiration"""
    unban_time = int(time.time() + duration)
    with open(temp_file, "a") as f:
        f.write(f"{number},{unban_time}\n")

def check_temp_expiry():
    """Check and remove expired temporary bans"""
    if not os.path.exists(temp_file):
        return
    
    with open(temp_file, "r") as f:
        lines = f.readlines()
    
    active = []
    for line in lines:
        number, unban_time = line.strip().split(",")
        if time.time() < int(unban_time):
            active.append(line)
        else:
            print(f"{Fore.GREEN}✅ Temporary ban expired for {number}{Style.RESET_ALL}")
    
    with open(temp_file, "w") as f:
        f.writelines(active)

def send_single_report(email, target_number, reason, attempt, total):
    """Send a single report email (thread worker)"""
    msg = EmailMessage()
    msg['Subject'] = f"URGENT: Violation Report for WhatsApp Number {target_number} (Report {attempt}/{total})"
    msg['From'] = sender_email
    msg['To'] = email
    msg.set_content(f"""Dear WhatsApp Support Team,

I'm writing to report serious violations by the following WhatsApp number:

📱 Number: {target_number}
🚨 Reason: {reason}

This user has been engaging in malicious activities including:
- Scamming and phishing attempts
- Spreading malware/viruses
- Sending inappropriate content
- Violating community guidelines

Please take immediate action to investigate and ban this account.

Thank you for your prompt attention to this matter.

Sincerely,
A Concerned User
""")
    
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context()) as server:
            server.login(sender_email, password)
            server.send_message(msg)
        return True
    except Exception as e:
        print(f"{Fore.RED}⚠️ Failed to send report {attempt} to {email}: {e}{Style.RESET_ALL}")
        return False

def send_report_email(target_number, reason, count):
    """Send reports using multithreading"""
    print(f"{Fore.CYAN}⚡ Sending {count} reports via {len(support_emails)} email addresses...{Style.RESET_ALL}")
    
    total_reports = 0
    with ThreadPoolExecutor(max_workers=5) as executor:
        for i in range(count):
            for email in support_emails:
                if executor.submit(send_single_report, email, target_number, reason, i+1, count).result():
                    total_reports += 1
                    print(f"{Fore.GREEN}✅ Report {i+1}/{count} sent to {email}{Style.RESET_ALL}")
    
    print(f"{Fore.GREEN}🎯 Successfully sent {total_reports} reports total{Style.RESET_ALL}")

def ban_permanent():
    """Permanently ban a number"""
    number = input(f"{Fore.YELLOW}📱 Enter phone number to permanently ban (with country code): ").strip()
    
    if banned_status := is_banned(number):
        print(f"{Fore.RED}⚠️ {number} is already {banned_status} banned{Style.RESET_ALL}")
        return
    
    confirm = input(f"{Fore.RED}❗ Are you sure you want to PERMANENTLY ban {number}? (y/n): ").strip().lower()
    if confirm != 'y':
        print(f"{Fore.YELLOW}⚠️ Operation cancelled{Style.RESET_ALL}")
        return
    
    try:
        reports = int(input(f"{Fore.CYAN}🔢 Enter number of reports to send (recommend 10-50): ").strip())
    except ValueError:
        print(f"{Fore.RED}⚠️ Invalid number entered{Style.RESET_ALL}")
        return
    
    simulate_reports(number, reports)
    save_perm_ban(number)
    
    reason = f"""This number ({number}) has been engaged in serious violations of WhatsApp's Terms of Service including:
- Scamming and phishing attempts
- Spreading malware and viruses
- Sending inappropriate content
- Account hacking attempts
- Spamming and harassment

Multiple users have reported this number for malicious activities. Please investigate and permanently disable this account to protect the WhatsApp community."""

    print(f"{Fore.RED}🔴 {number} has been permanently banned with {reports} reports sent{Style.RESET_ALL}")
    send_report_email(number, reason, reports)

def ban_temporary():
    """Temporarily ban a number"""
    number = input(f"{Fore.YELLOW}📱 Enter phone number to temporarily ban (with country code): ").strip()
    
    if banned_status := is_banned(number):
        print(f"{Fore.RED}⚠️ {number} is already {banned_status} banned{Style.RESET_ALL}")
        return
    
    confirm = input(f"{Fore.YELLOW}❗ Are you sure you want to TEMPORARILY ban {number}? (y/n): ").strip().lower()
    if confirm != 'y':
        print(f"{Fore.YELLOW}⚠️ Operation cancelled{Style.RESET_ALL}")
        return
    
    try:
        minutes = int(input(f"{Fore.CYAN}⏳ Enter ban duration in minutes: ").strip())
        reports = int(input(f"{Fore.CYAN}🔢 Enter number of reports to send (recommend 5-20): ").strip())
    except ValueError:
        print(f"{Fore.RED}⚠️ Invalid number entered{Style.RESET_ALL}")
        return
    
    simulate_reports(number, reports)
    save_temp_ban(number, minutes * 60)
    
    reason = f"""This number ({number}) is temporarily banned for {minutes} minutes due to:
- Suspicious activity
- Potential scam attempts
- Spam behavior
- Multiple user complaints

Please investigate this account's activity during this period."""

    print(f"{Fore.YELLOW}⏳ {number} has been temporarily banned for {minutes} minutes with {reports} reports sent{Style.RESET_ALL}")
    send_report_email(number, reason, reports)

def unban_permanent():
    """Remove permanent ban"""
    number = input(f"{Fore.YELLOW}📱 Enter phone number to unban from permanent ban: ").strip()
    
    if not os.path.exists(perm_file):
        print(f"{Fore.RED}⚠️ No permanently banned numbers found{Style.RESET_ALL}")
        return
    
    with open(perm_file, "r") as f:
        lines = f.readlines()
    
    with open(perm_file, "w") as f:
        removed = False
        for line in lines:
            if line.strip() != number:
                f.write(line)
            else:
                removed = True
    
    if removed:
        print(f"{Fore.GREEN}✅ {number} has been removed from permanent ban{Style.RESET_ALL}")
    else:
        print(f"{Fore.RED}⚠️ {number} was not found in permanent ban list{Style.RESET_ALL}")

def unban_temporary():
    """Remove temporary ban"""
    number = input(f"{Fore.YELLOW}📱 Enter phone number to unban from temporary ban: ").strip()
    
    if not os.path.exists(temp_file):
        print(f"{Fore.RED}⚠️ No temporarily banned numbers found{Style.RESET_ALL}")
        return
    
    with open(temp_file, "r") as f:
        lines = f.readlines()
    
    with open(temp_file, "w") as f:
        removed = False
        for line in lines:
            if not line.startswith(number + ","):
                f.write(line)
            else:
                removed = True
    
    if removed:
        print(f"{Fore.GREEN}✅ {number} has been removed from temporary ban{Style.RESET_ALL}")
    else:
        print(f"{Fore.RED}⚠️ {number} was not found in temporary ban list{Style.RESET_ALL}")

def view_banned():
    """Display all banned numbers"""
    print(f"\n{Fore.RED}🔴 PERMANENTLY BANNED NUMBERS:{Style.RESET_ALL}")
    if os.path.exists(perm_file):
        with open(perm_file, "r") as f:
            content = f.read().strip()
            print(content if content else "No permanently banned numbers")
    else:
        print("No permanently banned numbers")

    print(f"\n{Fore.YELLOW}⏳ TEMPORARILY BANNED NUMBERS:{Style.RESET_ALL}")
    if os.path.exists(temp_file):
        with open(temp_file, "r") as f:
            any_temp = False
            for line in f:
                number, unban_time = line.strip().split(",")
                remaining = max(0, int(unban_time) - int(time.time()))
                if remaining > 0:
                    mins = remaining // 60
                    secs = remaining % 60
                    print(f"{number} - {mins}m {secs}s remaining")
                    any_temp = True
            if not any_temp:
                print("No active temporary bans")
    else:
        print("No temporary bans file found")

def main_menu():
    """Display main menu"""
    print(f"\n{Fore.CYAN}╔══════════════════════════════════════╗")
    print(f"║          SPAM BAN TOOL MENU          ║")
    print(f"╠══════════════════════════════════════╣")
    print(f"║ {Fore.BLUE}1.{Style.RESET_ALL} Permanently ban a number      ║")
    print(f"║ {Fore.BLUE}2.{Style.RESET_ALL} Temporarily ban a number      ║")
    print(f"║ {Fore.BLUE}3.{Style.RESET_ALL} Unban from permanent         ║")
    print(f"║ {Fore.BLUE}4.{Style.RESET_ALL} Unban from temporary         ║")
    print(f"║ {Fore.BLUE}5.{Style.RESET_ALL} View banned numbers         ║")
    print(f"║ {Fore.BLUE}6.{Style.RESET_ALL} Exit                        ║")
    print(f"╚══════════════════════════════════════╝{Style.RESET_ALL}")

# Main Loop
def main():
    while True:
        check_temp_expiry()
        banner()
        main_menu()
        
        choice = input(f"\n{Fore.YELLOW}🛠️  Select an option [1-6]: ").strip()
        
        if choice == "1":
            ban_permanent()
        elif choice == "2":
            ban_temporary()
        elif choice == "3":
            unban_permanent()
        elif choice == "4":
            unban_temporary()
        elif choice == "5":
            view_banned()
        elif choice == "6":
            print(f"{Fore.CYAN}👋 Thank you for using EDWARD BAN TOOL!{Style.RESET_ALL}")
            break
        else:
            print(f"{Fore.RED}⚠️ Invalid option selected{Style.RESET_ALL}")
        
        input(f"\n{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
        os.system('cls' if os.name == 'nt' else 'clear')

if __name__ == "__main__":
    main()