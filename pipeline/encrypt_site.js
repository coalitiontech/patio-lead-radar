// Encrypt site/leads.json into site/leads.enc.json so the public page needs a password.
// AES-256-GCM, key from PBKDF2-SHA256 (WebCrypto-compatible). The password comes from the
// SITE_PASSWORD environment variable and is never written to disk.
//   SITE_PASSWORD=... node pipeline/encrypt_site.js
const fs = require("fs"), path = require("path"), crypto = require("crypto");
const pw = process.env.SITE_PASSWORD;
if (!pw) { console.error("Set SITE_PASSWORD"); process.exit(1); }
const site = path.join(__dirname, "..", "site");
const plain = fs.readFileSync(path.join(site, "leads.json"));
const salt = crypto.randomBytes(16), iv = crypto.randomBytes(12), iter = 310000;
const key = crypto.pbkdf2Sync(pw, salt, iter, 32, "sha256");
const c = crypto.createCipheriv("aes-256-gcm", key, iv);
const data = Buffer.concat([c.update(plain), c.final(), c.getAuthTag()]); // WebCrypto expects tag appended
fs.writeFileSync(path.join(site, "leads.enc.json"), JSON.stringify({ v: 1, iter, salt: salt.toString("base64"), iv: iv.toString("base64"), data: data.toString("base64") }));
fs.unlinkSync(path.join(site, "leads.json"));
console.log("site/leads.enc.json written (" + data.length + " bytes); plaintext removed");
