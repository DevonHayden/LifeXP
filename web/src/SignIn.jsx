import { useState } from "react";
import { Core, Typed } from "./Intro.jsx";

/** The first thing a visitor sees: create an account, or sign in to one. */
export default function SignIn({ api, onSignedIn }) {
  const [isNew, setIsNew] = useState(true);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [problem, setProblem] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setProblem("");
    try {
      await (isNew ? api.createAccount : api.signIn)(username, password);
      await onSignedIn(isNew);
    } catch (refusal) {
      setProblem(refusal.message);
      setBusy(false);
    }
  }

  const text = isNew ? "New user detected. State your name." : "Returning user. Identify yourself.";
  return (
    <main className="intro">
      <div className="scene"><Core /></div>
      <section className="speech" aria-label={isNew ? "Create an account" : "Sign in"}>
        <form onSubmit={submit}>
          <Typed key={text} text={text} />
          <label>
            Username
            <input name="username" value={username} maxLength={20} required autoFocus autoCapitalize="none" autoComplete="username" onChange={(event) => setUsername(event.target.value)} />
          </label>
          <label>
            Password{isNew && ", at least 8 characters"}
            <input name="password" type="password" value={password} required minLength={isNew ? 8 : undefined} autoComplete={isNew ? "new-password" : "current-password"} onChange={(event) => setPassword(event.target.value)} />
          </label>
          <p className="problem" role="status">{problem}</p>
          <div className="choices">
            <button className="primary" disabled={busy || !username.trim() || !password}>{isNew ? "Create account" : "Sign in"}</button>
            <button type="button" onClick={() => { setIsNew(!isNew); setProblem(""); }}>{isNew ? "I have an account" : "I am new"}</button>
          </div>
        </form>
      </section>
    </main>
  );
}
