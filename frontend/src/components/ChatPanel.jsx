import SendIcon from '@mui/icons-material/Send'
import SmartToyOutlinedIcon from '@mui/icons-material/SmartToyOutlined'
import PersonOutlinedIcon from '@mui/icons-material/PersonOutlined'
import RestartAltOutlinedIcon from '@mui/icons-material/RestartAltOutlined'
import {
  Alert,
  Box,
  Button,
  IconButton,
  Paper,
  Stack,
  TextField,
  Typography,
} from '@mui/material'
import { useEffect, useRef, useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { resetSession, submitChatMessage } from '../features/hcpInteraction/hcpInteractionSlice'
import TypingIndicator from './TypingIndicator'

const EXAMPLE_PROMPT = `I met Dr. Priya yesterday.

She was interested in CardioPlus.

She requested product samples.

Meeting was positive.`

function MessageBubble({ message }) {
  const isUser = message.role === 'user'
  const isError = message.meta?.isError

  return (
    <Stack
      direction="row"
      spacing={1.5}
      justifyContent={isUser ? 'flex-end' : 'flex-start'}
      alignItems="flex-start"
    >
      {!isUser && (
        <Box
          sx={{
            width: 36,
            height: 36,
            borderRadius: '50%',
            bgcolor: isError ? 'error.main' : 'primary.main',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            flexShrink: 0,
          }}
        >
          <SmartToyOutlinedIcon sx={{ fontSize: 20, color: '#fff' }} />
        </Box>
      )}

      <Paper
        elevation={0}
        sx={{
          px: 2,
          py: 1.5,
          maxWidth: '78%',
          bgcolor: isUser ? 'primary.main' : isError ? '#ffebee' : '#f0f4fa',
          color: isUser ? '#fff' : 'text.primary',
          border: '1px solid',
          borderColor: isUser ? 'primary.dark' : isError ? '#ef9a9a' : 'divider',
          borderRadius: isUser ? '16px 16px 4px 16px' : '16px 16px 16px 4px',
        }}
      >
        <Typography variant="body2" sx={{ whiteSpace: 'pre-wrap', lineHeight: 1.6 }}>
          {message.content}
        </Typography>
        {message.meta?.toolUsed && (
          <Typography
            variant="caption"
            sx={{
              display: 'block',
              mt: 1,
              opacity: 0.65,
              fontStyle: 'italic',
            }}
          >
            via {message.meta.toolUsed.replace(/_/g, ' ')}
          </Typography>
        )}
      </Paper>

      {isUser && (
        <Box
          sx={{
            width: 36,
            height: 36,
            borderRadius: '50%',
            bgcolor: '#e3eaf3',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            flexShrink: 0,
          }}
        >
          <PersonOutlinedIcon sx={{ fontSize: 20, color: 'primary.main' }} />
        </Box>
      )}
    </Stack>
  )
}

export default function ChatPanel() {
  const dispatch = useDispatch()
  const { messages, loading, error } = useSelector((state) => state.hcpInteraction)
  const [input, setInput] = useState('')
  const chatEndRef = useRef(null)
  const inputRef = useRef(null)

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  const handleSubmit = (event) => {
    event.preventDefault()
    const trimmed = input.trim()
    if (!trimmed || loading) return
    dispatch(submitChatMessage(trimmed))
    setInput('')
  }

  const handleKeyDown = (event) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault()
      handleSubmit(event)
    }
  }

  return (
    <Paper
      elevation={0}
      sx={{
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        borderRadius: 0,
        overflow: 'hidden',
      }}
    >
      <Box
        sx={{
          px: 3,
          py: 2.5,
          bgcolor: 'primary.main',
          color: '#fff',
        }}
      >
        <Stack direction="row" justifyContent="space-between" alignItems="center">
          <Box>
            <Typography variant="h6" fontWeight={700} color="inherit">
              AI Assistant
            </Typography>
            <Typography variant="caption" sx={{ opacity: 0.85 }}>
                LangGraph · Groq AI
            </Typography>
          </Box>
          <Button
            size="small"
            startIcon={<RestartAltOutlinedIcon />}
            onClick={() => dispatch(resetSession())}
            sx={{
              color: '#fff',
              borderColor: 'rgba(255,255,255,0.4)',
              '&:hover': { borderColor: '#fff', bgcolor: 'rgba(255,255,255,0.1)' },
            }}
            variant="outlined"
          >
            Reset
          </Button>
        </Stack>
      </Box>

      <Box
        sx={{
          flex: 1,
          overflowY: 'auto',
          px: 3,
          py: 2.5,
          bgcolor: '#ffffff',
        }}
      >
        <Stack spacing={2}>
          {messages.map((message) => (
            <MessageBubble key={message.id} message={message} />
          ))}
          {loading && <TypingIndicator />}
          <div ref={chatEndRef} />
        </Stack>
      </Box>

      {error && (
        <Alert severity="error" sx={{ mx: 3, mb: 0, borderRadius: 2 }}>
          {error}
        </Alert>
      )}

      <Box
        sx={{
          px: 3,
          py: 2,
          bgcolor: '#f8fafc',
          borderTop: '1px solid',
          borderColor: 'divider',
        }}
      >
        <Button
          size="small"
          variant="text"
          onClick={() => setInput(EXAMPLE_PROMPT)}
          disabled={loading}
          sx={{ mb: 1.5, color: 'primary.main' }}
        >
          Load example interaction
        </Button>

        <Box component="form" onSubmit={handleSubmit}>
          <Stack direction="row" spacing={1} alignItems="flex-end">
            <TextField
              inputRef={inputRef}
              fullWidth
              multiline
              maxRows={5}
              placeholder="Describe your HCP interaction in natural language..."
              value={input}
              onChange={(event) => setInput(event.target.value)}
              onKeyDown={handleKeyDown}
              disabled={loading}
              size="small"
              sx={{
                '& .MuiOutlinedInput-root': {
                  bgcolor: '#fff',
                  borderRadius: 2,
                },
              }}
            />
            <IconButton
              type="submit"
              disabled={loading || !input.trim()}
              sx={{
                width: 44,
                height: 44,
                bgcolor: 'primary.main',
                color: '#fff',
                '&:hover': { bgcolor: 'primary.dark' },
                '&.Mui-disabled': { bgcolor: '#e3eaf3', color: '#9fa8da' },
              }}
            >
              <SendIcon fontSize="small" />
            </IconButton>
          </Stack>
        </Box>
      </Box>
    </Paper>
  )
}
