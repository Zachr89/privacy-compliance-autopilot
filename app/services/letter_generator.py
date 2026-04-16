from datetime import datetime

def generate_deletion_letter(
    service_name: str,
    user_name: str,
    user_email: str,
    request_type: str
) -> str:
    """Generate GDPR or CCPA deletion request letter"""
    
    current_date = datetime.now().strftime("%B %d, %Y")
    
    if request_type == "gdpr":
        return f"""Subject: GDPR Article 17 - Right to Erasure Request

Dear {service_name.title()} Data Protection Officer,

I am writing to formally request the erasure of all personal data you hold about me, in accordance with Article 17 of the General Data Protection Regulation (GDPR).

**Requester Information:**
Name: {user_name}
Email: {user_email}
Date: {current_date}

**Request Details:**
I hereby exercise my right to erasure as provided under Article 17 GDPR. I request that you:

1. Delete all personal data you have collected about me, including but not limited to:
   - Account information and profile data
   - Usage data, logs, and analytics
   - Location data and device information
   - Communication records
   - Any data obtained from third parties

2. Confirm in writing that you have complied with this request within 30 days, as required by GDPR Article 12(3).

3. Notify any third parties with whom you have shared my personal data about this erasure request, as required by GDPR Article 19.

**Legal Basis:**
This request is made under Article 17(1)(a) of the GDPR, as I withdraw my consent for the processing of my personal data. Additionally, I am not aware of any legal grounds that would prevent you from complying with this request under Article 17(3).

**Verification:**
Should you require additional information to verify my identity, please contact me at the email address provided above. However, please note that any such request must be proportionate and should not require excessive information beyond what is necessary to verify my identity.

**Response Deadline:**
I expect a response to this request within one month of receipt, as mandated by Article 12(3) of the GDPR. If you require an extension, please notify me within the initial one-month period and provide justification for the delay.

**Complaints:**
Please be advised that if you fail to comply with this request, I reserve the right to lodge a complaint with the relevant supervisory authority.

Sincerely,
{user_name}
{user_email}
"""
    
    else:  # CCPA
        return f"""Subject: California Consumer Privacy Act (CCPA) - Request to Delete Personal Information

Dear {service_name.title()} Privacy Team,

I am writing to formally request the deletion of all personal information you have collected about me, as guaranteed under the California Consumer Privacy Act (CCPA).

**Requester Information:**
Name: {user_name}
Email: {user_email}
Date: {current_date}

**Request Details:**
Pursuant to California Civil Code Section 1798.105, I request that you:

1. Delete all personal information you have collected from me, including but not limited to:
   - Personal identifiers (name, email, IP address, device ID)
   - Commercial information and purchase history
   - Internet or network activity information
   - Geolocation data
   - Inferences drawn from any of the above

2. Direct any service providers or contractors to delete my personal information from their records.

3. Provide written confirmation that you have complied with this deletion request.

**Legal Rights:**
Under CCPA Section 1798.105(c), I understand that you must:
- Delete my personal information from your records
- Direct your service providers to delete my personal information
- Comply with this request within 45 days (with a possible 45-day extension if necessary)

**Exceptions:**
I understand that you may deny this request only if retaining my information is necessary for specific purposes outlined in CCPA Section 1798.105(d). If you believe any exception applies, please provide a detailed explanation.

**Verification:**
If you require additional information to verify my identity, please contact me at the email address above. Per CCPA regulations, you may only request information reasonably necessary to verify my identity.

**Response Timeline:**
I expect a response within 45 days of receiving this request. If you need additional time, please notify me within the initial 45-day period and explain the reason for the extension.

**Non-Discrimination:**
Please note that under CCPA Section 1798.125, I have the right not to receive discriminatory treatment for exercising my privacy rights.

Thank you for your prompt attention to this matter.

Sincerely,
{user_name}
{user_email}
"""
