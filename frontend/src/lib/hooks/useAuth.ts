import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { api, User } from '../api'

export function useAuth() {
  const queryClient = useQueryClient()

  const { data: user, isLoading, error } = useQuery({
    queryKey: ['auth', 'user'],
    queryFn: async () => {
      const token = localStorage.getItem('access_token')
      if (!token) return null
      
      try {
        const response = await api.get('/api/auth/me')
        return response.data as User
      } catch {
        localStorage.removeItem('access_token')
        localStorage.removeItem('user')
        return null
      }
    },
    staleTime: 5 * 60 * 1000, // 5 minutes
    retry: false,
  })

  const loginMutation = useMutation({
    mutationFn: async ({ email, password }: { email: string; password: string }) => {
      const response = await api.post('/api/auth/login', { email, password })
      return response.data
    },
    onSuccess: (data) => {
      localStorage.setItem('access_token', data.access_token)
      localStorage.setItem('user', JSON.stringify(data.user))
      queryClient.setQueryData(['auth', 'user'], data.user)
    },
  })

  const registerMutation = useMutation({
    mutationFn: async ({ 
      email, 
      password, 
      first_name, 
      last_name 
    }: { 
      email: string; 
      password: string; 
      first_name?: string; 
      last_name?: string 
    }) => {
      const response = await api.post('/api/auth/register', {
        email,
        password,
        first_name,
        last_name,
      })
      return response.data
    },
    onSuccess: (data) => {
      localStorage.setItem('access_token', data.access_token)
      localStorage.setItem('user', JSON.stringify(data.user))
      queryClient.setQueryData(['auth', 'user'], data.user)
    },
  })

  const logout = () => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('user')
    queryClient.setQueryData(['auth', 'user'], null)
  }

  return {
    user,
    isLoading,
    error,
    login: loginMutation.mutateAsync,
    register: registerMutation.mutateAsync,
    logout,
    isLoggingIn: loginMutation.isPending,
    isRegistering: registerMutation.isPending,
  }
}
