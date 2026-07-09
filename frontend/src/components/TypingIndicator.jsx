import SmartToyOutlinedIcon from '@mui/icons-material/SmartToyOutlined'
import { Box, Paper, Stack, Typography } from '@mui/material'

export default function TypingIndicator() {
  return (
    <Stack direction="row" spacing={1.5} alignItems="flex-start">
      <Box
        sx={{
          width: 36,
          height: 36,
          borderRadius: '50%',
          bgcolor: 'primary.main',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          flexShrink: 0,
        }}
      >
        <SmartToyOutlinedIcon sx={{ fontSize: 20, color: '#fff' }} />
      </Box>

      <Paper
        elevation={0}
        sx={{
          px: 2,
          py: 1.5,
          bgcolor: '#f0f4fa',
          border: '1px solid',
          borderColor: 'divider',
          borderRadius: '16px 16px 16px 4px',
        }}
      >
        <Stack direction="row" spacing={1.5} alignItems="center">
          <Stack direction="row" spacing={0.6} alignItems="center" sx={{ py: 0.5 }}>
            <span className="typing-dot" />
            <span className="typing-dot" />
            <span className="typing-dot" />
          </Stack>
          <Typography variant="caption" color="text.secondary" fontWeight={500}>
            AI is thinking...
          </Typography>
        </Stack>
      </Paper>
    </Stack>
  )
}
