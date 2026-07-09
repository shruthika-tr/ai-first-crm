import { Box } from '@mui/material'
import AppHeader from './components/AppHeader'
import ChatPanel from './components/ChatPanel'
import InteractionForm from './components/InteractionForm'

export default function App() {
  return (
    <Box
      sx={{
        height: '100vh',
        display: 'flex',
        flexDirection: 'column',
        overflow: 'hidden',
      }}
    >
      <AppHeader />

      <Box
        sx={{
          flex: 1,
          display: 'flex',
          flexDirection: { xs: 'column', md: 'row' },
          overflow: 'hidden',
        }}
      >
        {/* Left — Interaction Form (40%) */}
        <Box
          sx={{
            width: { xs: '100%', md: '40%' },
            height: { xs: 'auto', md: '100%' },
            maxHeight: { xs: '50vh', md: 'none' },
            flexShrink: 0,
            overflow: 'hidden',
          }}
        >
          <InteractionForm />
        </Box>

        {/* Right — AI Chat (60%) */}
        <Box
          sx={{
            width: { xs: '100%', md: '60%' },
            flex: { xs: 1, md: 'unset' },
            height: { xs: 'auto', md: '100%' },
            overflow: 'hidden',
          }}
        >
          <ChatPanel />
        </Box>
      </Box>
    </Box>
  )
}
