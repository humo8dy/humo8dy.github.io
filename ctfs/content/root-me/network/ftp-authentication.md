# FTP - authentication (Root-Me)

## Challenge Info
* **Category:** Network / Packet capture analysis
* **Points:** 5
* **Goal:** Recover the password used by the user in an authenticated FTP session.

---

## Analysis

At first glance, opening `ch1.pcap` in a text editor shows that it is **not** a standard binary PCAP file—it is a plain-text **Communications Trace** exported from an **IBM OS/400 (AS/400)** system.

### The Trap: EBCDIC vs. ASCII
In the trace output, the right-hand column attempts to decode the payload bytes as **EBCDIC** instead of **ASCII**. Because of this:
* The **Telnet** session on port `23` (starting at Record 53) appears human-readable and exposes credentials (`[REDACTED_TELNET_USERNAME]` / `[REDACTED_TELNET_PASSWORD]` in Record 72), which is a decoy since the challenge specifically asks for the **FTP** password.
* The **FTP** control session on port `21` appears as garbled characters in the right-hand column, so we must read the **Hex** bytes directly and decode them as **ASCII**.

### Following the FTP Stream (Port 21)
Filtering for traffic between `[CLIENT_ENDPOINT]` (client) and `[FTP_SERVER_ENDPOINT]` (FTP server):

1. **Record 8 (Client $\rightarrow$ Server)**
    - **Hex:** `[REDACTED_CREDENTIAL_BYTES]`
    - **ASCII:** `USER [REDACTED_PASSWORD]\r\n`

2. **Record 9 (Server $\rightarrow$ Client)**
    - **Hex:** `33 33 31 20 45 6E 74 65 72 20 70 61 73 73 77 6F 72 64 2E 0D 0A`
    - **ASCII:** `331 Enter password.\r\n`

3. **Record 11 (Client $\rightarrow$ Server)**
    - **Hex:** `[REDACTED_CREDENTIAL_BYTES]`
    - **ASCII:** `PASS [REDACTED_PASSWORD]\r\n`

4. **Record 13 (Server $\rightarrow$ Client)**
    - **Hex:** `[REDACTED_SERVER_RESPONSE_BYTES]`
    - **ASCII:** `230 [REDACTED_PASSWORD] logged on.\r\n`

### Quick Verification (Python)
```python
data = {
    # Credential-bearing frames are intentionally omitted from this public example.
    "Record 9": "33333120456E7465722070617373776F72642E0D0A",
}

for rec, hex_str in data.items():
    print(f"{rec}: {bytes.fromhex(hex_str).decode('ascii').strip()}")
```

---

## Flag / Password
Note that while the server echoes the username in uppercase (`[REDACTED_PASSWORD]`), the actual password sent by the client in the `PASS` command is lowercase:

**`[REDACTED_PASSWORD]`**
