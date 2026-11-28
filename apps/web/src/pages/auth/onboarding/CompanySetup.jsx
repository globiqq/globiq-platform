import { useState } from 'react'

import { useAuth } from '../authContext.jsx'

import { OnbArt } from './OnbArt.jsx'
import { BackLink, ChoiceCards, PageHeading, PrimaryButton } from './onbForm.jsx'

// Step 3, first screen: create a new company, or join an existing one.
export default function CompanySetup() {
  const { t, go } = useAuth()
  const text = t.onb.setup
  const [choice, setChoice] = useState('create')

  const submit = (event) => {
    event.preventDefault()
    go(choice === 'create' ? '/company/create' : '/company/join')
  }

  return (
    <form className="onb-form onb-form--setup" onSubmit={submit}>
      <PageHeading
        art={<OnbArt kind="setup" />}
        titleA={text.titleA}
        titleB={text.titleB}
        subtitle={text.subtitle}
      />

      <ChoiceCards big value={choice} onChange={setChoice} texts={text} label={text.choose} />

      <PrimaryButton>{t.onb.continue}</PrimaryButton>

      <BackLink to="/verify-email">{text.back}</BackLink>
    </form>
  )
}
