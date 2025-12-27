# VPN & MFA Setup Guide
Secure Access for Hearthline Goods Employees

Creation Date: February 15, 2025

Intended Audience: All Hearthline Goods Employees, IT Support
***
## Purpose and Scope

**Document Goals**
- To provide clear, stepwise guidance for setting up and maintaining secure access to Hearthline Goods' internal network and systems.
- Ensure all employees can self-service common setup and recovery tasks, reducing reliance on IT support.
- Maintain compliance with our security policies and external regulations.

**Topics Covered**
- Virtual Private Network (VPN) client installation and configuration.
- Multi-Factor Authentication (MFA) enrollment and management.
- Procedures for MFA reset and device recovery.
- Troubleshooting common issues and support contacts.

*As Maya Lin from Content Ops always says, 'A clear map prevents a lost journey.' Let's get you connected securely.*
***
## Secure Access Overview
The security of company and customer data is a non-negotiable obligation for all personnel. Access to internal resources is predicated on two core security controls: VPN and MFA.

**1. Virtual Private Network (VPN)**
- The VPN creates an encrypted tunnel from your device to the Hearthline Goods network. It is required that this tunnel be active for accessing any internal service (e.g., file shares, internal dashboards) when you are not physically located in a company office. This ensures data in transit is protected from interception.

**2. Multi-Factor Authentication (MFA)**
- MFA provides a secondary layer of identity verification beyond a password. It is mandated for all systems handling sensitive data (per CCPA §1798.150). An authentication attempt must be validated by something you know (password) and something you have (e.g., an authenticator app code, a hardware key). This control mitigates unauthorized access from compromised credentials.

*Procedural adherence is mandatory. Deviations from these established protocols will be flagged by automated compliance monitoring. In the event of force majeure, contact IT Security immediately.*
***
## Supported Operating Systems for VPN Client (1/2)

| OS Name | Version | Supported | % User Base | Release Date | Notes/Support Period Formula |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Windows 11 | 24H2 | Y | 15% | Oct 2024 | Supported until Oct 2029 |
| Windows 11 | 23H2 | Y | 35% | Nov 2023 | Supported until Nov 2028 |
| Windows 10 | 22H2 | Y | 28% | Oct 2022 | Supported until Oct 2025 (Upgrade Required) |
| macOS 15 | Sequoia | Y | 5% | Oct 2024 | Supported until Oct 2027 |
| macOS 14 | Sonoma | Y | 10% | Sep 2023 | Supported until Sep 2026 |
| macOS 13 | Ventura | N | 2% | Oct 2022 | Support ends Dec 2025. Upgrade now. |
***
## Supported Operating Systems for VPN Client (2/2)

| OS Name | Version | Supported | % User Base | Release Date | Notes/Support Period Formula |
| :--- | :--- | :--- | :--- | :--- | :--- |
| iOS | 18+ | Y | 45% (Mobile) | Sep 2024 | Current & previous major version supported |
| iOS | 17+ | Y | 30% (Mobile) | Sep 2023 | Current & previous major version supported |
| Android | 15+ | Y | 15% (Mobile) | Oct 2024 | Current & previous 2 major versions |
| Android | 14+ | Y | 25% (Mobile) | Oct 2023 | Current & previous 2 major versions |
| Chrome OS | 119+ | N | <1% | Nov 2023 | Not supported for corporate VPN access |
| Windows 8.1 | All | N | <1% | Oct 2013 | Out of support. Must upgrade. |

*Note from Sofia Greer: This table is generated directly from our asset management system. If your OS is listed as unsupported, please file a ticket for an upgrade path. We cannot make exceptions for EOL operating systems.*
***
## VPN Profile Configuration Parameters
Stepwise, here are the exact parameters required for the standard Hearthline Goods VPN profile. Accuracy is critical for a successful connection.

- **Profile Name:** HG-VPN-Std-2025
- **VPN Server:** vpn.hearthlinegoods.com
- **Authentication:** Azure AD
- **Required Group:** VPN-Users
- **Split Tunnel:** Enabled
- **DNS Suffix:** hearthlinegoods.local
- **Protocol:** IKEv2

*In summary: enter these values exactly as shown. The 'Required Group' is automatically assigned by IT based on your role. If you receive an error related to group membership, please contact the Helpdesk.*
***
## MFA Reset and Recovery: Introduction
An MFA reset is required when access to all registered authentication factors is lost. It is a security-sensitive process that must be handled with extreme care to prevent unauthorized account takeover.

**Common Scenarios Requiring a Reset:**
- Loss, theft, or replacement of your primary device (e.g., your smartphone with the authenticator app).
- Forgetting your password and being unable to use self-service password reset due to MFA lock-out.
- A reasonable security concern, such as suspected compromise of an existing factor.

**Compliance Mandates:**
- All MFA reset procedures are governed by internal policy HG-SEC-004 and external regulations (e.g., CCPA). Company mandates secure authentication and proper identity proofing for all factor resets. This is not merely a suggestion; it is a requirement to protect both company and customer data. Failure to adhere may result in disciplinary action.
***
## Approved MFA Recovery Methods

**1. Helpdesk Reproof + Temporary Access Code**
- This is the primary method. Requires live verification of a government-issued ID with an IT support agent.
**2. Backup Codes**
- If you have previously generated and safely stored your one-time use backup codes, these can be used to regain access.
**3. Hardware Security Key (FIDO2)**
- If you have a registered FIDO2 key, it can be used as a recovery factor after identity reproofing.
**4. Temporary SMS One-Time Codes**
- Permitted for a maximum of 24 hours to facilitate the re-enrollment of an approved primary factor (e.g., Authenticator App).

**NOT Permitted:**
- Email-only resets; use of SMS beyond the 24-hour grace period; using unenrolled personal devices without a full identity reproof.

[CHART id='CH-01'] *Side-by-side comparison of approved vs. not permitted MFA recovery methods, showing relative security levels.* [/CHART]
***
## Stepwise MFA Reset & VPN Reconfiguration
Follow this sequence precisely. This process ensures your identity is verified before new credentials are issued. A stitch in time saves nine, especially where security is concerned.

[CHART id='CH-02'] *Flowchart of the MFA reset and VPN reconfiguration process, from identity verification to final connection test.* [/CHART]

1.  **Identity Verification**
    Verify gov't ID with IT. Confirm employee_id & email.
2.  **MFA Reset**
    IT removes existing MFA methods from your account.
3.  **Re-enrollment**
    IT issues Temporary Access Code. You re-enroll factors.
4.  **Factor Setup**
    - Re-enroll MS Authenticator (Primary)
    - Re-enroll FIDO2 Key (Secondary)
    - Temp SMS allowed for 24h
5.  **VPN Reconfiguration**
    Remove old VPN profile and re-create it. Test connection.
***
## Troubleshooting Common Issues

| Problem | Symptom | Solution | Escalate To |
| :--- | :--- | :--- | :--- |
| VPN Connection Fails | Error message: 'Policy Mismatch' or 'Authentication Failed' | Double-check all VPN profile settings from Slide 5. Ensure you are in the 'VPN-Users' Azure group. | IT Helpdesk |
| MFA Push Not Received | Login prompt appears, but no notification on your phone. | Open the Microsoft Authenticator app manually. Check phone's network connection. Try the 'Use a code' option instead. | IT Helpdesk |
| Invalid MFA Code | Authenticator app code is rejected. | Check the time/date on your phone is set to 'Automatic'. Time drift is a common gotcha and will cause codes to fail. | IT Helpdesk |
| Access Denied to Resource | VPN is connected, but a specific server or share is unreachable. | You may lack specific permissions. This isn't a VPN/MFA issue. No worries, just contact the resource owner or your manager. | Resource Owner |

[CHART id='CH-03'] *Pie chart visualizing the distribution of top IT support tickets in Q4 2024, with VPN Config Errors being the most common.* [/CHART]

*Piper's Pro-Tip: 90% of the time, it's a typo in the server name or a time sync issue. Check the simple stuff first, it's too easy to overlook!*
***
## Security & Compliance Reminders

**Safeguarding Credentials**
- Your password and MFA factors are your responsibility. They must not be shared under any circumstances.
- Do not approve MFA push notifications that you did not initiate. This is a primary vector for attack.
- Store physical security keys and backup codes in a secure, private location, separate from your primary device.

**Reporting Suspicious Activity**
- Any unexpected MFA prompts or account access alerts must be reported to the IT Security team immediately via the security-incident@hearthlinegoods.com alias.

**Compliance Reminders**
- Use of VPN and MFA is logged and audited for compliance with policies HG-SEC-002 and HG-SEC-004.
- Access to systems containing PII (Personally Identifiable Information) is strictly controlled via Role-Based Access Control (RBAC) and requires active MFA.
- All access control measures are subject to periodic review by the Security & Compliance team.
***
## Resources & Support Contacts
For immediate assistance or to report an issue, please use the following contacts.

**IT Helpdesk (For general setup, connection issues, and MFA resets)**
- Email: helpdesk@hearthlinegoods.com
- Phone: x4357 (HELP)
- Self-Service Portal: http://helpdesk.hearthlinegoods.local

**IT Security (For reporting suspicious activity or security incidents)**
- Email: security-incident@hearthlinegoods.com (High Priority)

**Quick Links & Knowledge Base (KB)**
- KB Article: Password Policy (KB001023)
- KB Article: Using Your FIDO2 Security Key (KB001045)
- Microsoft MFA Management Portal: https://aka.ms/mysecurityinfo
***
## Summary & Best Practices
Alright, let's wrap this up. Getting connected securely is the first step to being productive. Keep these points in mind and you'll be golden.

**Recap of Major Points**
- VPN is your secure tunnel to our network. Always use it when off-site.
- MFA is your digital bodyguard. Keep your factors safe and never approve a request you didn't make.
- If you get locked out, the Helpdesk is your first port of call for a secure, verified reset.

**'Before You Finish' Checklist**
- Have you successfully connected to the VPN?
- Is Microsoft Authenticator enrolled as your primary MFA method?
- Have you enrolled a secondary method (like a FIDO2 key or backup phone number)?
- Do you know where your MFA backup codes are stored? (Hint: generate and save them now!)

*No worries if you hit a snag. Just follow the troubleshooting guide or give the Helpdesk a buzz. Too easy.*
***
## Appendix: Frequently Asked Questions (1/2)

**Q: Why is Split Tunneling enabled on the VPN?**
A (from Sofia): Split tunneling is enabled to optimize performance. It means only traffic destined for Hearthline Goods' internal network (hearthlinegoods.local) goes through the VPN tunnel. Your general internet traffic (e.g., streaming music, browsing news) goes through your regular internet connection. This reduces load on our network and improves your browsing speed.

**Q: Can I use an authenticator app other than Microsoft Authenticator?**
A (from Piper): While other TOTP (Time-based One-Time Password) apps might work for generating codes, Microsoft Authenticator is our standard because it supports push notifications, which are more secure and user-friendly. We strongly recommend you stick with the standard. It makes support much easier if something goes wrong.
***
## Appendix: Frequently Asked Questions (2/2)

**Q: Why can't I use SMS as my primary MFA method?**
A (from Miles): SMS is vulnerable to SIM-swapping attacks and is considered a weaker form of authentication by industry standards (NIST SP 800-63B). It is permitted only as a temporary recovery method for a 24-hour period to mitigate risk while a stronger factor, like an authenticator app or hardware key, is being enrolled. This is a mandatory compliance control.

**Q: Do I need to be on the VPN to access cloud services like Office 365?**
A (from Maya): Generally, no. Public-facing cloud services like Office 365, Teams, and Workday are accessible directly from the internet. However, they are all protected by MFA. The VPN is specifically for resources that reside inside our private corporate network, such as file servers, internal databases, and certain legacy applications.