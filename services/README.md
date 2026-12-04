<img src="../.github/assets/header-services.png" alt="Globiq Services" width="100%">

# Independently executable processing (conditional)

Put a runtime under `services/` **only** when isolation, resource profile, operational ownership or asynchronous execution justify a separate process/deployment. A logical module is not automatically a microservice.

The current candidate is `document-processor/`. Development may start in-process or as a background worker according to tested needs. Deployment architecture remains open.
