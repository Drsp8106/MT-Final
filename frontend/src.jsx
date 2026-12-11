import React, {useState, useEffect} from 'react';
import {createRoot} from 'react-dom/client';
import './style.css';

function Input({name, label, ...attrs}) {
  return <label>{label}<input name={name} required {...attrs}/></label>;
}
function App() {
  const [user,setUser]=useState(null), [ready,setReady]=useState(false), [error,setError]=useState(''), [busy,setBusy]=useState(false);
  async function refresh() {
    const response=await fetch('/api/state');
    if(response.status===401) setUser(null);
    else if(response.ok) setUser(await response.json());
    else throw Error('Could not load your list. Refresh to try again.');
  }
  useEffect(()=>{refresh().catch(e=>setError(e.message)).finally(()=>setReady(true));},[]);
  async function send(path,data,form) {
    setBusy(true); setError('');
    try {
      const response=await fetch('/api/'+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
      if(!response.ok) throw Error((await response.json()).error || 'Could not save.');
      form?.reset(); await refresh();
    } catch(e) {setError(e.message);} finally {setBusy(false);}
  }
  function submit(path) {
    return e=>{
      e.preventDefault();
      const form=e.currentTarget, data=Object.fromEntries(new FormData(form));
      if(data.quantity) data.quantity=Number(data.quantity);
      send(path || e.nativeEvent.submitter?.value || 'account/login',data,form);
    };
  }
  return <main><header><strong>FridgePlan</strong>{user && <button disabled={busy} onClick={()=>send('account/logout',{})}>Sign out</button>}</header>
    {error && <p role="alert">{error}</p>}
    {!ready ? <p>Loading…</p> : !user ? <section><h1>Your group’s groceries</h1><form onSubmit={submit()}>
      <Input label="Username" name="username" maxLength="40"/><Input label="Password" name="password" type="password" maxLength="128"/>
      <div><button disabled={busy} value="account/login">Sign in</button> <button disabled={busy} value="account/register">Create account</button></div>
      <small>Use at least 8 characters when creating an account.</small></form></section>
    : !user.group ? <><h1>Your group</h1><section><form onSubmit={submit('group/create')}><Input label="Group name" name="name" maxLength="80"/><button disabled={busy}>Create group</button></form></section>
    <section><form onSubmit={submit('group/join')}><Input label="Invite code" name="code"/><button disabled={busy}>Join group</button></form></section></>
    : <><h1>{user.group.name}</h1><p>Invite code: <strong>{user.group.code}</strong></p><section><h2>Trip budget</h2><form onSubmit={submit('budget')}>
    <Input label="Budget limit ($)" name="amount" type="number" min="0" step=".01" defaultValue={user.budget?.limit || ''}/><button disabled={busy}>Save budget</button></form>
    {user.budget && <p>Estimated: ${user.budget.estimated} · Spent: ${user.budget.actual} · Remaining: ${user.budget.remaining}</p>}</section>
    <section><h2>Pantry</h2><form onSubmit={submit('pantry')}>
    <Input label="Supply" name="name" maxLength="80"/><Input label="Quantity on hand" name="quantity" type="number" min="0" max="999" defaultValue="1"/>
    <Input label="Low-stock alert at" name="low_stock_at" type="number" min="0" max="999" defaultValue="1"/><button disabled={busy}>Add pantry item</button></form>
    {user.pantry.map(item=><article key={item.id}><strong>{item.name}</strong> · {item.quantity} on hand {item.low && <strong> · Low stock</strong>}
    <button disabled={busy || item.quantity===0} onClick={()=>send('pantry/'+item.id+'/update',{quantity:item.quantity-1})}>Use one</button>
    <button disabled={busy} onClick={()=>send('pantry/'+item.id+'/update',{quantity:item.quantity+1})}>Restock one</button></article>)}
    {!!user.suggestions.length && <p>Suggested for your next trip: {user.suggestions.join(', ')}</p>}</section>
    <section><h2>Add groceries</h2><form onSubmit={submit('items')}>
    <Input label="Item" name="name" maxLength="80"/><Input label="Quantity" name="quantity" type="number" min="1" max="999" defaultValue="1"/>
    <Input label="Estimated total ($)" name="estimate" type="number" min="0" step=".01"/><button disabled={busy}>Add item</button></form></section>
    <section><h2>Shopping list</h2><button disabled={busy} onClick={()=>refresh().catch(e=>setError(e.message))}>Refresh list</button>
    {!user.items.length && <p>Your grocery list is empty.</p>}{user.items.map(item=><article key={item.id}><h3>{item.quantity} × {item.name}</h3><p>Estimated total: ${item.estimate}</p>
    {item.actual!==null ? <strong>Purchased · ${item.actual}</strong> : <form onSubmit={submit('items/'+item.id+'/purchase')}><Input label="Actual total ($)" name="actual" type="number" min="0" step=".01"/><button disabled={busy}>Mark purchased</button></form>}</article>)}</section></>}
    </main>;
}
createRoot(document.getElementById('root')).render(<App/>);
