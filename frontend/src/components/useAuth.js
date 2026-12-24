import { createContext, useContext } from 'react'

export const AuthContext = createContext(null)

// { user, loading, login, register, logout }: user is {id, email}, or null for a visitor.
export function useAuth() {
  return useContext(AuthContext)
}
