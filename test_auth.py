# test_auth.py
import imaplib
imaplib.Debug = 4
M = imaplib.IMAP4_SSL("imap.gmail.com", 993)
M.login("tonadresse@gmail.com", "codeclientgoogle")
print("C'est NICK NICKEL"); M.logout()
