"""The rights of the application role, in one place: the shared environments get them and the local checks run with them.

They are the tested list for the present routes. Nothing here creates a role, or gives a way around a tenant policy.
"""


def protected(role):
    """The tables of migrations 0019 and 0020."""
    return f"""
    GRANT SELECT ON identity_organization, identity_membership, identity_admingrant, identity_invitation,
        identity_membershipevent, identity_membershipversion, identity_rightsversion TO {role};
    GRANT INSERT ON identity_organization, identity_membership, identity_admingrant, identity_invitation,
        identity_membershipevent, identity_rightsversion, identity_authorizationevidence TO {role};
    GRANT UPDATE (status, role, revision) ON identity_membership TO {role};
    GRANT UPDATE (closed_at) ON identity_invitation TO {role};
"""


def runtime(role):
    return f"""{protected(role)}
    GRANT SELECT ON auth_user, identity_accountsecurity, identity_sessiongrant, identity_securityevent,
        identity_emailcredential, identity_founderbootstrap TO {role};
    GRANT UPDATE (last_login) ON auth_user TO {role};
    GRANT INSERT ON identity_sessiongrant, identity_securityevent TO {role};
    GRANT SELECT, INSERT ON identity_signinfailure TO {role};
    GRANT UPDATE (revoked_at) ON identity_sessiongrant TO {role};
    GRANT UPDATE (organization_id) ON identity_founderbootstrap TO {role};
    GRANT USAGE ON identity_securityevent_id_seq, identity_signinfailure_id_seq, identity_membershipevent_id_seq
        TO {role};
    GRANT SELECT ON identity_casegrant, identity_documentgrant TO {role};
    GRANT SELECT, INSERT ON identity_tradecase, identity_document, identity_documentversion, identity_uploadintent,
        identity_committedintent, identity_auditdecisionrecord TO {role};
    GRANT SELECT ON identity_policyversion TO {role};
    GRANT INSERT ON identity_refusalsignal TO {role};
"""
