# Task 3: Server Configuration as Code

Script: check.py checks 10 baseline items on api-01, api-02 and web-01.

## Result

api-01: DIFFERENT X11Forwarding (yes, should be no), DIFFERENT MaxAuthTries (6, should be 3), DIFFERENT sanjib account still exists. Everything else OK.
api-02: DIFFERENT sanjib account still exists. Everything else OK. Also UPSTREAM_TIMEOUT_S=30 in app.env and proxy_read_timeout 30s in nginx (baseline 10).
web-01: all 10 checks OK.

## Differences: allowed or repair?

- api-01 X11Forwarding yes: must be repaired. No ops note allows it.
- api-01 MaxAuthTries 6: must be repaired. Baseline says 3.
- api-01 and api-02 sanjib account: must be repaired. OPS-NOTES says Sanjib left on 31 Oct and his account was removed from some servers, the rest tomorrow. That never happened on api-01/api-02. A former employee keeping sudo access is the most dangerous difference.
- api-02 timeout 30: must be repaired. It was a Diwali sale test on 20 Oct, to revert after the sale; sale ended 3 Nov.
- web-01 TLS settings: allowed. OPS-NOTES 12 Nov says new TLS settings approved for all web servers.

## Repair (do not run on a real server)

```bash
# api-01 sshd fixes
sudo sed -i 's/^X11Forwarding.*/X11Forwarding no/' /etc/ssh/sshd_config
sudo sed -i 's/^MaxAuthTries.*/MaxAuthTries 3/' /etc/ssh/sshd_config
sudo sshd -t && sudo systemctl reload ssh

# api-01 and api-02: remove former employee account
sudo userdel -r sanjib
```

## Explanation (write in your own words before submitting)

The most dangerous difference is the sanjib account still existing with sudo on api-01 and api-02, because he left the company and should have lost access the same day. A script is better than checking by hand because it checks every server the same way, never gets tired or skips a line, and can run again after every change. Checking by hand is slow and people miss things, like the account removal that was promised but never finished. With configuration as code, the desired state is written down once and drift is found automatically. That makes servers consistent and audits easy.
