# Start small
   python brehas.py -s <hash></parameter>
<parameter name="new_str">1. **Start Conservative**
```bash
   # Start small
   python brehas.py -s <hash>
   
   # Then escalate
   python brehas.py -s <hash> -w rockyou.txt
   python brehas.py -s <hash> -w rockyou.txt --rules best64
```

2. **Use Sessions for Long Jobs**
```bash
   # Always name long operations
   python brehas.py -s <hash> -m ?a --min 1 --max 8 --session long_job
```

3. **Monitor Temperature**
```bash
   # On laptops or extended runs
   python brehas.py -s <hash> -m ?a --show-temp
```

4. **Save Important Results**
```bash
   # Always output to file for records
   python brehas.py --hashes dump.txt -w rockyou.txt -o results.txt
```

5. **Test Before Full Run**
```bash
   # Test with small sample first
   head -n 100000 rockyou.txt > test.txt
   python brehas.py -s <hash> -w test.txt
```

### 11.3 Efficiency Best Practices

1. **Choose Right Attack Mode**
   - Known pattern? → Mask attack
   - Human password? → Wordlist + rules
   - Random? → Brute force
   - Corporate? → Hybrid attack

2. **Optimize Mask Patterns**
```bash
   # Instead of: ?a?a?a?a?a?a?a?a (too broad)
   # Use: ?l?l?l?l?d?d?d?d (more targeted)
```

3. **Layer Your Attacks**
```bash
   # Layer 1: Common (instant)
   python brehas.py -s <hash>
   
   # Layer 2: Wordlist (minutes)
   python brehas.py -s <hash> -w rockyou.txt
   
   # Layer 3: Wordlist + rules (hours)
   python brehas.py -s <hash> -w rockyou.txt --rules best64
   
   # Layer 4: Hybrid (days)
   python brehas.py -s <hash> -w rockyou.txt --hybrid-suffix ?d?d?d
   
   # Layer 5: Brute force (weeks+)
   python brehas.py -s <hash> -m ?a --min 1 --max 6
```

4. **Batch Processing**
```bash
   # Instead of one by one
   python brehas.py -s hash1
   python brehas.py -s hash2
   python brehas.py -s hash3
   
   # Do all at once
   python brehas.py --hashes all_hashes.txt -w rockyou.txt
```

### 11.4 Documentation Best Practices

1. **Keep Attack Logs**
```bash
   # Log your commands
   echo "$(date): python brehas.py -s <hash> -w rockyou.txt" >> attack_log.txt
```

2. **Document Results**
```
   Date: 2025-01-13
   Target: Corporate password audit
   Hashes: 150
   Cracked: 89 (59%)
   Time: 4h 23m
   Method: rockyou.txt + best64 rules
```

3. **Track Success Rates**
   - Which wordlists work best
   - Which patterns are common
   - Optimize future attacks

---

## 12. FAQ

### Q1: How long will it take to crack my hash?

**A:** It depends on:
- Hash algorithm (MD5 is faster than SHA-512)
- Password complexity (4 digits vs 10 random characters)
- Your hardware (CPU vs GPU)
- Attack method (wordlist vs brute force)

**Examples:**
- 4-digit PIN: < 1 second
- 6-digit PIN: 2 seconds (CPU), 0.1 seconds (GPU)
- rockyou.txt (14M words): 30 seconds to 2 minutes
- 8 random lowercase: ~4 hours (GPU), days (CPU)
- 8 random all characters: years to centuries

### Q2: Why can't it crack my hash?

**Possible reasons:**
1. **Wrong hash type** - Verify the algorithm
2. **Password not in wordlist** - Try larger wordlist or brute force
3. **Complex password** - Would take too long to brute force
4. **Salted hash** - Need salt information (not supported yet)
5. **Custom algorithm** - Not a standard hash type

### Q3: Is GPU really faster than CPU?

**A:** Yes! Dramatically:
- CPU (8 cores): ~450 MH/s (MD5)
- GPU (RTX 3080): ~25,000 MH/s (55x faster)
- GPU (RTX 4090): ~50,000 MH/s (111x faster)

For short operations, difference is minimal. For brute force, GPU is essential.

### Q4: Can I crack salted hashes?

**A:** Not yet in v5.0. Salted hashes require:
- Salt value
- Salt position (prefix/suffix)
- Custom algorithm implementation

Feature planned for v6.0.

### Q5: What's the strongest hash I can crack?

**A:** All supported algorithms are equally "crackable" - it's about the password, not the hash:
- Weak password + strong hash = crackable
- Strong password + weak hash = very difficult

SHA-512 is "stronger" only because it's slower to compute.

### Q6: How do I know if a password is "strong"?

**Strong passwords:**
- 12+ characters
- Mixed case, numbers, symbols
- No dictionary words
- No patterns
- Unique (not reused)

**Example:**
- Weak: `password123` (cracked in seconds)
- Medium: `MyDog2024!` (cracked in minutes to hours)
- Strong: `Tr7$mK9@pLq2Vx` (years to crack)

### Q7: Can I distribute across multiple computers?

**A:** Distributed mode is planned for v6.0. Currently, you can:
- Run different attack modes on different machines
- Split wordlists manually
- Use different mask ranges

### Q8: How much does GPU help?

**Speed comparison (MD5):**
```
CPU i7 (8 cores):     450 MH/s
GPU GTX 1080:       8,000 MH/s  (17x faster)
GPU RTX 3080:      25,000 MH/s  (55x faster)
GPU RTX 4090:      50,000 MH/s  (111x faster)
```

For short wordlist attacks: minimal difference
For brute force: GPU is essential

### Q9: Why does it say "0 tested" when it found the password?

**A:** This happens when:
- Password found in first batch (< 5000 tries)
- Counter hasn't updated yet
- Very fast GPU
- Small wordlist

It's a display issue only - password was still found!

### Q10: How to crack multiple different hash types?

**A:** Currently, all hashes in one run must be same type. For mixed types:
```bash
# Separate by type
grep "^.{32}$" all_hashes.txt > md5_hashes.txt
grep "^.{64}$" all_hashes.txt > sha256_hashes.txt

# Crack separately
python brehas.py --hashes md5_hashes.txt -w rockyou.txt
python brehas.py --hashes sha256_hashes.txt -w rockyou.txt
```

---

## 13. Appendix

### 13.1 Hash Examples for Testing
```bash
# MD5
5f4dcc3b5aa765d61d8327deb882cf99  # password
e10adc3949ba59abbe56e057f20f883e  # 123456
25f9e794323b453885f5181f1b624d0b  # 123456789

# SHA-1
5baa61e4c9b93f3f0682250b6cf8331b7ee68fd8  # password
7c4a8d09ca3762af61e59520943dc26494f8941b  # 123456

# SHA-256
5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8  # password
8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92  # 123456
```

### 13.2 Wordlist Resources

**Free Wordlists:**
- RockyYou: https://github.com/brannondorsey/naive-hashcat/releases/download/data/rockyou.txt
- SecLists: https://github.com/danielmiessler/SecLists
- Weakpass: https://weakpass.com/
- CrackStation: https://crackstation.net/crackstation-wordlist-password-cracking-dictionary.htm

**Wordlist Locations (Kali Linux):**
```bash
/usr/share/wordlists/rockyou.txt.gz
/usr/share/wordlists/dirb/
/usr/share/wordlists/metasploit/
/usr/share/seclists/
```

### 13.3 Useful Commands

**Generate Custom Wordlist:**
```bash
# Extract words from website
curl https://example.com | grep -oE '\w{4,}' | sort -u > custom.txt

# Combine multiple files
cat file1.txt file2.txt file3.txt | sort -u > combined.txt

# Remove duplicates
sort -u wordlist.txt > wordlist_unique.txt

# Create custom patterns
crunch 8 8 -t admin@@@ > admin_patterns.txt
```

**Hash Generation (for testing):**
```bash
# MD5
echo -n "password" | md5sum

# SHA-256
echo -n "password" | sha256sum

# From file
md5sum file.txt
sha256sum file.txt
```

### 13.4 Performance Reference

**Time Estimates (CPU - 8 cores):**

| Pattern | Combinations | Estimated Time |
|---------|--------------|----------------|
| ?d?d?d?d | 10,000 | < 1 second |
| ?d?d?d?d?d?d | 1,000,000 | 2 seconds |
| ?d?d?d?d?d?d?d?d | 100,000,000 | 3 minutes |
| ?l?l?l?l | 456,976 | 1 second |
| ?l?l?l?l?l?l | 308,915,776 | 10 minutes |
| ?l?l?l?l?l?l?l?l | 208,827,064,576 | 5 days |
| ?a?a?a?a | 7,311,616 | 15 seconds |
| ?a?a?a?a?a?a | 689,869,781,056 | 18 days |

**Time Estimates (GPU - RTX 3080):**

| Pattern | Combinations | Estimated Time |
|---------|--------------|----------------|
| ?d?d?d?d?d?d?d?d | 100,000,000 | 4 seconds |
| ?l?l?l?l?l?l?l?l | 208,827,064,576 | 2 hours |
| ?a?a?a?a?a?a | 689,869,781,056 | 8 hours |

### 13.5 Glossary

- **Hash**: One-way cryptographic function output
- **Brute Force**: Trying all possible combinations
- **Dictionary Attack**: Trying words from a list
- **Hybrid Attack**: Combining wordlist with patterns
- **Mask**: Pattern definition for password generation
- **Salt**: Random data added to hash (prevents rainbow tables)
- **Rainbow Table**: Precomputed hash lookup table
- **Collision**: Two inputs producing same hash
- **Algorithm**: Mathematical function used for hashing
- **Plaintext**: Original unencrypted password
- **Session**: Saved progress for resume capability
- **Rules**: Password mutation/transformation logic
- **Candidate**: Password guess being tested
- **Hash Rate**: Passwords tested per second (H/s, KH/s, MH/s, GH/s)
- **ETA**: Estimated Time to Arrival (completion)
- **Charset**: Set of allowed characters
- **Keyspace**: Total possible password combinations

### 13.6 Version History

**v5.0.0 (Current)**
- Session management
- Multi-hash support
- Hybrid attacks
- Progress bar with ETA
- Temperature monitoring
- Rules engine
- GPU optimization

**v4.0.0**
- Mask attack support
- Colored output
- Variable length support

**v3.0.0**
- Smart password generation
- Multiple attack modes

**v2.0.0**
- Enterprise features
- Bug fixes

**v1.0.0**
- Initial release

### 13.7 Support and Community

**Get Help:**
- GitHub Issues: https://github.com/MohamedNamper333/brehas-ultimate/issues
- Documentation: https://github.com/MohamedNamper333/brehas-ultimate/wiki
- Email: your.email@example.com

**Contribute:**
- Submit bugs
- Request features
- Contribute code
- Improve documentation
- Share success stories

**Stay Updated:**
- Star the repository
- Watch for releases
- Follow on Twitter
- Join Discord

---

## 📝 Final Notes

This manual covers Brehas Ultimate Pro v5.0.0. For the latest documentation, always check:

📚 https://github.com/MohamedNamper333/brehas-ultimate

**Remember:**
- ✅ Use responsibly and legally
- ✅ Get proper authorization
- ✅ Respect privacy and laws
- ✅ Learn and improve security
- ✅ Give back to community

---

**Document Version:** 1.0  
**Last Updated:** January 13, 2025  
**Author:** Your Name  
**License:** MIT

---

<p align="center">
  <b>Happy (Legal) Cracking! 🔐</b>
</p></parameter>
