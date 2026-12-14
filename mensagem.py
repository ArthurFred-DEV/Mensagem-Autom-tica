"""Preview or schedule one WhatsApp message for an opted-in recipient."""

import argparse
from datetime import datetime
import re
import sys

WAIT_SECONDS = 15
MIN_LEAD_SECONDS = 30


def phone_number(value):
    """Accept international numbers, without separators or extensions."""
    value = value.strip()
    if not re.fullmatch(r"\+[1-9][0-9]{7,14}", value):
        raise argparse.ArgumentTypeError(
            "use + followed by 8 to 15 digits including the country code"
        )
    return value


def clock_time(value):
    if not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", value):
        raise argparse.ArgumentTypeError("use a 24-hour time (HH:MM)")
    return int(value[:2]), int(value[3:])


def seconds_until(schedule, now):
    hour, minute = schedule
    target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    return (target - now).total_seconds()


def load_sender():
    # Import only after confirmation: the dependency can initialize GUI/network code.
    from pywhatkit import sendwhatmsg

    return sendwhatmsg


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--at", required=True, type=clock_time, metavar="HH:MM",
                        help="local time today (24-hour clock)")
    parser.add_argument("--phone", type=phone_number, help="international number")
    parser.add_argument("--message", help="message text")
    parser.add_argument("--send", action="store_true",
                        help="attempt to send after interactive confirmation")
    args = parser.parse_args(argv)

    try:
        phone = args.phone if args.phone is not None else phone_number(
            input("Recipient in international format: ")
        )
        message = args.message if args.message is not None else input("Message: ")
    except argparse.ArgumentTypeError as error:
        parser.error(str(error))
    except (EOFError, KeyboardInterrupt):
        print("\nCanceled. No send attempted.", file=sys.stderr)
        return 1

    if not message.strip():
        parser.error("message cannot be empty")

    masked_phone = "*" * (len(phone) - 4) + phone[-4:]
    hour, minute = args.at

    if not args.send:
        print(f"DRY RUN: one message to {masked_phone} at {hour:02d}:{minute:02d} (local time)")
        print(f"Message: {message}")
        return 0

    def check_send_time():
        if seconds_until(args.at, datetime.now()) < MIN_LEAD_SECONDS:
            parser.error("choose a time today at least 30 seconds in the future")

    check_send_time()
    print(f"One message to {masked_phone} at {hour:02d}:{minute:02d} today (local time)")
    print(f"Message: {message}")
    try:
        confirmation = input("Type SEND if the recipient has opted in: ")
    except (EOFError, KeyboardInterrupt):
        confirmation = ""
    if confirmation.strip() != "SEND":
        print("\nCanceled. No send attempted.", file=sys.stderr)
        return 1

    check_send_time()
    try:
        sender = load_sender()
    except ModuleNotFoundError:
        print("Sending requires the dependencies in requirements.txt.", file=sys.stderr)
        return 1
    except Exception as error:
        print(f"Could not start the sender ({type(error).__name__}). "
              "Check your desktop, browser and network.", file=sys.stderr)
        return 1

    check_send_time()
    try:
        sender(phone, message, hour, minute, wait_time=WAIT_SECONDS)
    except KeyboardInterrupt:
        print("\nStopped. Check WhatsApp Web before retrying.", file=sys.stderr)
        return 1
    except Exception as error:
        # The dependency may include recipient or message details in error text.
        print(f"Send attempt reported an error ({type(error).__name__}). "
              "Check WhatsApp Web before retrying.", file=sys.stderr)
        return 1

    print("Send attempt finished. Check WhatsApp Web to verify delivery.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
