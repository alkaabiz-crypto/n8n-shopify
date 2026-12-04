# Glowud order sender

`forward.mjs` sends new cash-on-delivery orders from the Glowud Shopify store to Dropify Gulf.
The workflow `.github/workflows/glowud-orders.yml` runs it every 10 minutes from `master`.

## Secrets

| Secret | Value |
|---|---|
| `SHOPIFY_CLIENT_SECRET` | Client secret of the Dev Dashboard app "Glowud order sender" |
| `DROPIFY_EMAIL` | Email of the Dropify seller account |
| `DROPIFY_PASSWORD` | Password of the Dropify seller account |

## Tags on Shopify orders

- `dropify-sent` and `DFY-1234`: the order is in Dropify.
- `dropify-error` and `dropify-skip`: the order was not sent. Send it by hand, then remove both tags to let the sender retry.

A push to the Glowud branch only checks the Dropify and Shopify sign-in.

Gift sets (car-scent-set, parents-gift-set) become 2 Dropify orders each. The second order gets its break-even price.
