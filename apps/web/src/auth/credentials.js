// The request rules of IC-EP01-SESSION v3.1.0, checked before anything is sent.

const EMAIL = /^(?=[^@]{1,64}@)[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+)*@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+(?![\s\S])/

export const PASSWORD_MAX_LENGTH = 128

// Only outer ASCII spaces are removed from a typed address.
export const trimEmail = (value) => value.replace(/^ +| +$/g, '')

export const isSignInEmail = (value) => value.length >= 5 && value.length <= 254 && EMAIL.test(value)

// The password is never changed. Length is counted in characters, as the server does.
export const passwordTooLong = (value) => [...value].length > PASSWORD_MAX_LENGTH
