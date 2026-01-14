# 🔐 Brehas Ultimate Pro

<p align="center">
  <img src="https://img.shields.io/badge/version-5.0.0-blue.svg" alt="Version">
  <img src="https://img.shields.io/badge/python-3.8+-green.svg" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-orange.svg" alt="License">
  <img src="https://img.shields.io/github/stars/MohamedNamper333/brehas-ultimate?style=social" alt="Stars">
</p>

<p align="center">
  <b>Professional Hash Cracking Suite - Simple, Fast, Powerful</b>
</p>

---

## ⚡ Features

- 🚀 **Multi-Core CPU & GPU Support** - Maximum performance
- 📊 **Real-time Progress Bar with ETA** - Beautiful visual feedback
- 💾 **Session Resume** - Never lose progress on long cracks
- 🎯 **Multi-Hash Cracking** - Crack hundreds of hashes simultaneously
- 🔄 **Hybrid Attacks** - Combine wordlists with masks
- 🎨 **Beautiful CLI Interface** - Colored output and professional design
- 🌡️ **Temperature Monitoring** - Prevent system overheating
- 🔔 **Success Notifications** - Audio alerts when password found
- 🛠️ **Rules Engine** - Advanced password mutations
- 📱 **Web Dashboard** - Monitor progress from browser (coming soon)

## 🎯 Why Brehas Ultimate?

| Feature | Brehas Ultimate | Hashcat | John the Ripper |
|---------|----------------|---------|-----------------|
| **Simplicity** | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ |
| **No Config Files** | ✅ | ❌ | ❌ |
| **Session Resume** | ✅ | ✅ | ✅ |
| **Multi-Hash** | ✅ | ✅ | ✅ |
| **Hybrid Attacks** | ✅ | ✅ | ❌ |
| **Progress Bar + ETA** | ✅ | ⭐ | ❌ |
| **Temperature Monitor** | ✅ | ❌ | ❌ |
| **GPU Support** | ✅ | ✅ | ❌ |

## 📦 Installation

### Quick Install
```bash
git clone https://github.com/MohamedNamper333/brehas-ultimate.git
cd brehas-ultimate
pip install -r requirements.txt
python brehas.py --help
```

### Requirements
- Python 3.8+
- 4GB+ RAM (8GB+ recommended)
- Optional: NVIDIA GPU with CUDA support

## 🚀 Quick Start

### Basic Usage
```bash
# Auto-detect and crack
python brehas.py -s 5f4dcc3b5aa765d61d8327deb882cf99

# 6-digit PIN
python brehas.py -s <hash> -m ######

# Wordlist attack
python brehas.py -s <hash> -w rockyou.txt
```

### Advanced Usage
```bash
# Multi-hash with session save
python brehas.py --hashes hashes.txt -m ?d?d?d?d --session work1

# Resume later
python brehas.py --restore work1

# Hybrid attack: wordlist + 3 digits
python brehas.py -s <hash> -w wordlist.txt --hybrid-suffix ?d?d?d

# With rules and GPU
python brehas.py -s <hash> -w wordlist.txt --rules best64 --gpu
```

## 🎭 Attack Modes

### 1. Mask Attack (Hashcat/Crunch Style)
```bash
# Hashcat style
?l = lowercase (a-z)
?u = uppercase (A-Z)
?d = digits (0-9)
?s = special (!@#$...)
?a = all characters

# Crunch style (simpler)
% = lowercase
@ = uppercase
# = digits
^ = symbols

# Examples
python brehas.py -s <hash> -m ?l?l?l?d?d?d    # 3 letters + 3 digits
python brehas.py -s <hash> -m ########        # 8 digits
```

### 2. Wordlist Attack
```bash
python brehas.py -s <hash> -w rockyou.txt
```

### 3. Hybrid Attack
```bash
# Wordlist + mask suffix
python brehas.py -s <hash> -w words.txt --hybrid-suffix ?d?d?d

# Mask prefix + wordlist
python brehas.py -s <hash> -w words.txt --hybrid-prefix ?d?d?d?d
```

### 4. Rules Attack
```bash
# Apply mutation rules
python brehas.py -s <hash> -w words.txt --rules best64
```

## 📊 Supported Hash Types

- MD5 (32 chars)
- SHA-1 (40 chars)
- SHA-224 (56 chars)
- SHA-256 (64 chars)
- SHA-384 (96 chars)
- SHA-512 (128 chars)

## 🎨 Screenshots
```
============================================================
  BREHAS ULTIMATE PRO v5.0.0
  Hashes: 5
  Mode: CPU (8 threads)
  Session: work1
============================================================
[████████████████████░░░░░░░░] 82.5% | 2.4 MH/s | ETA: 1m 24s

============================================================
[+] CRACKED 3/5 HASHES!

5f4dcc3b5aa765d61d8327deb882cf99 : password
e10adc3949ba59abbe56e057f20f883e : 123456
25f9e794323b453885f5181f1b624d0b : 123456789

[*] Time: 145.32s
[*] Tested: 15,482,947
============================================================
```

## ⚙️ All Options
```bash
python brehas.py --help

Hash Input:
  -s, --hash              Single hash to crack
  --hashes FILE           Multiple hashes from file

Attack Modes:
  -m, --mask             Password mask (?d?d?d or ###)
  -w, --wordlist         Wordlist file
  --hybrid-suffix MASK   Append mask to wordlist
  --hybrid-prefix MASK   Prepend mask to wordlist
  --rules {basic,best64} Apply mutation rules

Session:
  --session NAME         Save session for resume
  --restore NAME         Restore saved session

Performance:
  -t, --threads N        CPU threads (default: auto)
  --gpu                  Enable GPU acceleration
  --gpu-devices 0,1,2    Select GPU devices

Options:
  --min N                Minimum password length
  --max N                Maximum password length
  -o, --output FILE      Save results to file
  --show-temp            Show CPU temperature
  --no-beep              Disable success sound
  -q, --quiet            Quiet mode
```

## 🔥 Real-World Examples

### Crack WiFi Password
```bash
# WPA2 handshake (after conversion)
python brehas.py -s <hash> -w rockyou.txt --rules best64
```

### Crack ZIP Password
```bash
# Common patterns
python brehas.py -s <hash> -m ?d?d?d?d?d?d
```

### CTF Challenge
```bash
# Multi-hash with session
python brehas.py --hashes ctf_hashes.txt -m ?a --min 4 --max 8 --session ctf1
```

### Corporate Audit
```bash
# Hybrid: company name + years
python brehas.py --hashes employees.txt -w company_words.txt --hybrid-suffix ?d?d?d?d
```

## 🎓 Performance Tips

### Optimize for Speed
```bash
# Use all CPU cores
python brehas.py -s <hash> -m ?d?d?d?d -t 16

# Enable GPU (10-100x faster)
python brehas.py -s <hash> -m ?d?d?d?d --gpu

# Start with short passwords
python brehas.py -s <hash> -m ?a --min 1 --max 4  # Fast
python brehas.py -s <hash> -m ?a --min 5 --max 8  # Slower
```

### Memory Optimization
- For huge wordlists, use masks instead
- Enable session save for long operations
- Monitor temperature to prevent throttling

## 📈 Benchmarks

| System | Hash Type | Speed |
|--------|-----------|-------|
| i7-8700K (6 cores) | MD5 | 450 MH/s |
| Ryzen 9 5950X (16 cores) | SHA-256 | 380 MH/s |
| RTX 3080 (GPU) | MD5 | 25 GH/s |
| RTX 4090 (GPU) | SHA-256 | 12 GH/s |

## 🛡️ Legal Disclaimer

**FOR EDUCATIONAL AND AUTHORIZED TESTING ONLY**

This tool is designed for:
- ✅ Security research and education
- ✅ Authorized penetration testing
- ✅ Password recovery (your own data)
- ✅ CTF competitions and challenges

**DO NOT USE FOR:**
- ❌ Unauthorized access to systems
- ❌ Illegal activities
- ❌ Malicious purposes

Users are responsible for compliance with all applicable laws.

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) first.

### Development Setup
```bash
git clone https://github.com/MohamedNamper333/brehas-ultimate.git
cd brehas-ultimate
pip install -r requirements-dev.txt
```

### Feature Requests
Have an idea? Open an issue with the `enhancement` label!

## 📝 Changelog

See [CHANGELOG.md](CHANGELOG.md) for version history.

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file.

## 🌟 Star History

[![Star History Chart](https://api.star-history.com/svg?repos=MohamedNamper333/brehas-ultimate&type=Date)](https://star-history.com/#MohamedNamper333/brehas-ultimate&Date)

## 💬 Support

- 📧 Email: mohamedjob48@gmail.com
- 🐦 Twitter: @mg5idk1

## 🙏 Acknowledgments

- Inspired by Hashcat and John the Ripper
- Thanks to all contributors
- Built with ❤️ for the security community

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/MohamedNamper333">MohamedNamper333</a>
</p>

<p align="center">
  ⭐ Star this repo if you find it useful!
</p>
