# WiFi Cracking Examples

## Example 1: Home Network Testing
```bash
# Capture handshake from your own network
sudo airodump-ng -c 6 --bssid YOUR:MA:C wlan0mon -w home

# Crack with common passwords
python brehas.py -f home-01.cap -w wifi-common.txt

# Result: WiFi [HomeNetwork]: home-01.cap : FamilyName2024
```

## Example 2: Corporate Network (Authorized Test)
```bash
# Captured: CompanyWiFi

# Try company-specific patterns
echo "CompanyName" > company.txt

python brehas.py -f corporate.cap -w company.txt --hybrid-suffix ?d?d?d?d

# Tries: CompanyName2020, CompanyName2021, etc.
```

## Example 3: GPU Acceleration
```bash
# CPU (slow - 1K PMK/s)
python brehas.py -f wifi.cap -w rockyou.txt

# GPU (fast - 50K PMK/s)
python brehas.py -f wifi.cap -w rockyou.txt --gpu
```

## Example 4: Session Management
```bash
# Start long crack
python brehas.py -f difficult.cap -w huge.txt --session longcrack

# (Work for hours...)
# (Interrupt with Ctrl+C)

# Resume next day
python brehas.py --restore longcrack
```

## Example 5: Multiple Networks
```bash
cat > networks.txt << EOF
home.cap
office.cap
lab.cap
EOF

python brehas.py --files networks.txt -w rockyou.txt --gpu -o results.txt
```
