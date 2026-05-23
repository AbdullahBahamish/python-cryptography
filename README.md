# Cryptography Coursework Application

Tkinter desktop application demonstrating classical and modern cryptographic techniques in a single educational interface. The project includes text encryption workflows, RSA hybrid encryption, HMAC authentication, bcrypt-based user login, and RSA-backed file encryption/decryption.

## Features

- Tkinter GUI with login, registration, and separate classical/modern crypto screens
- Classical cipher support with encrypt, decrypt, and cracking utilities
- AES and DES encryption across multiple operating modes
- RSA hybrid encryption using RSA-OAEP and an AES session key
- HMAC-SHA256 generation and verification
- File encryption/decryption with persistent metadata for original file restoration
- Local bcrypt password hashing for user accounts

## Supported Algorithms

- Classical: Caesar, Monoalphabetic Substitution, Vigenere, Playfair, Vernam
- Modern symmetric: AES, DES
- Asymmetric: RSA hybrid encryption with OAEP
- Authentication: HMAC-SHA256

## Installation

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run the application from the repository root:

```bash
python main.py
```

Use the login screen to register a local user, then open either the classical or modern cryptography sections from the home screen.

## Security Notes

- RSA encryption uses OAEP padding.
- Passwords are hashed with `bcrypt`.
- AES and DES keys are derived from user-provided passwords using PBKDF2-HMAC-SHA256.
- DES is included for educational purposes and should not be used for real-world secure systems.
- File encryption metadata is embedded in the encrypted payload so decrypted files can recover their original extension after restart.

## Screenshots

- Placeholder: add application screenshots here for the login screen, classical tab, and modern tab.

## Educational Disclaimer

This project is intended for coursework and learning. It demonstrates cryptographic concepts and UI integration, but it is not a hardened production security product.

