from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, timedelta
import requests
from db import get_all_sites, update_site_status_and_lastseen, update_last_reported
from zulip_messenger import send_message

def check_site(url, error_phrases=None):
    if error_phrases is None:
        error_phrases = [
            "the website encountered an unexpected error. try again later."
        ]
    try:
        resp = requests.get(url, timeout=10)
        html = resp.text.lower()
        if resp.status_code != 200:
            return False, f"Status code {resp.status_code}"

        for phrase in error_phrases:
            if phrase.lower() in html:
                return False, f"Error phrase detected: '{phrase}'"
        return True, None  # Site is UP
    except Exception as e:
        return False, str(e)  # return actual Python exception text

def check_sites_job():
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    sites = get_all_sites()

    for url, db_status, last_seen, report_sent, error_msg in sites:
        
        is_up, error_msg = check_site(url)

        if is_up:
            if db_status in ("DOWN"):
                send_message("Site "+url+" is working again!")    
            update_site_status_and_lastseen(url, "UP", now, "-")
                

        else:
            if db_status in ("UP", "UNKNOWN"):
                update_site_status_and_lastseen(url, "DOWN", now, error_msg)

def alert_job():
    now = datetime.now()
    sites = get_all_sites()

    down_sites = [] 

    for url, status, last_seen_str, report_sent_str, error_msg in sites:
        if status != "DOWN" or not last_seen_str:
            continue

        last_seen = datetime.strptime(last_seen_str, "%Y-%m-%d %H:%M:%S")
        last_reported = (
            datetime.strptime(report_sent_str, "%Y-%m-%d %H:%M:%S")
            if report_sent_str else datetime.min
        )

        # Only add if 1 hour passed since last report
        if (now - last_reported) >= timedelta(hours=1):
            down_sites.append((url, last_seen_str, error_msg))

    if not down_sites:
        return

    # Build Markdown table
    message = "**🚨 Some sites are DOWN!**\n\n"
    message += "| Site | Last Seen | Error |\n"
    message += "|------|-----------|-------|\n"
    for url, last_seen_str, error_msg in down_sites:
        msg_err = error_msg if error_msg else "-"
        message += f"| `{url}` | `{last_seen_str}` | `{msg_err}` |\n"

    send_message(message)

    for url, _, _ in down_sites:
        update_last_reported(url, now.strftime("%Y-%m-%d %H:%M:%S"))

def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(check_sites_job, 'interval', seconds=10)
    scheduler.add_job(alert_job, 'interval', seconds=10)
    scheduler.start()

