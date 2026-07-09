import AutoAwesomeOutlinedIcon from '@mui/icons-material/AutoAwesomeOutlined'
import LockOutlinedIcon from '@mui/icons-material/LockOutlined'
import {
  Box,
  Chip,
  Divider,
  InputAdornment,
  Paper,
  Stack,
  TextField,
  Typography,
} from '@mui/material'
import { useSelector } from 'react-redux'

const FORM_FIELDS = [
  { key: 'hcp_name', label: 'HCP Name' },
  { key: 'interaction_date', label: 'Interaction Date' },
  { key: 'meeting_type', label: 'Meeting Type' },
  { key: 'products_discussed', label: 'Products Discussed', multiline: true, rows: 2 },
  { key: 'sentiment', label: 'Sentiment' },
  { key: 'samples_requested', label: 'Samples Shared', multiline: true, rows: 2 },
  { key: 'follow_up_required', label: 'Follow-up Required', multiline: true, rows: 2 },
  { key: 'summary', label: 'Summary', multiline: true, rows: 3 },
  { key: 'notes', label: 'Notes', multiline: true, rows: 4 },
]

function ReadOnlyField({ label, value, multiline = false, rows = 1 }) {
  const hasValue = Boolean(value)

  return (
    <TextField
      label={label}
      value={value || ''}
      placeholder="Awaiting AI input..."
      fullWidth
      multiline={multiline}
      rows={multiline ? rows : undefined}
      InputProps={{
        readOnly: true,
        endAdornment: (
          <InputAdornment position="end">
            <LockOutlinedIcon sx={{ fontSize: 16, color: 'text.disabled', opacity: 0.5 }} />
          </InputAdornment>
        ),
      }}
      InputLabelProps={{ shrink: true }}
      variant="outlined"
      size="small"
      sx={{
        '& .MuiOutlinedInput-root': {
          borderRadius: 2,
          '& fieldset': {
            borderColor: hasValue ? 'primary.light' : 'divider',
          },
          '&:hover fieldset': {
            borderColor: hasValue ? 'primary.main' : 'divider',
          },
        },
        '& .MuiInputBase-input': {
          cursor: 'default',
          color: hasValue ? 'text.primary' : 'text.disabled',
          fontWeight: hasValue ? 500 : 400,
        },
        pointerEvents: 'none',
      }}
    />
  )
}

export default function InteractionForm() {
  const { form, saved, interactionId, lastIntent } = useSelector((state) => state.hcpInteraction)

  const filledCount = FORM_FIELDS.filter((f) => form[f.key]).length

  return (
    <Paper
      elevation={0}
      sx={{
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        borderRight: { md: '1px solid' },
        borderColor: 'divider',
        borderRadius: 0,
        overflow: 'hidden',
      }}
    >
      <Box
        sx={{
          px: 3,
          py: 2.5,
          bgcolor: '#f8fafc',
          borderBottom: '1px solid',
          borderColor: 'divider',
        }}
      >
        <Stack direction="row" alignItems="center" spacing={1} mb={0.5}>
          <AutoAwesomeOutlinedIcon sx={{ color: 'primary.main', fontSize: 20 }} />
          <Typography variant="h6" color="primary.dark">
            Interaction Form
          </Typography>
        </Stack>
        <Typography variant="body2" color="text.secondary">
          Read-only — populated automatically by the AI assistant
        </Typography>

        <Stack direction="row" spacing={1} flexWrap="wrap" useFlexGap sx={{ mt: 1.5 }}>
          <Chip
            label={`${filledCount}/${FORM_FIELDS.length} fields filled`}
            size="small"
            variant="outlined"
            color="primary"
          />
          {saved && <Chip label="Saved to CRM" size="small" color="success" />}
          {lastIntent && (
            <Chip
              label={lastIntent.replace(/_/g, ' ')}
              size="small"
              sx={{ bgcolor: 'primary.light', color: '#fff' }}
            />
          )}
        </Stack>
      </Box>

      <Box sx={{ flex: 1, overflowY: 'auto', px: 3, py: 2.5 }}>
        <Stack spacing={2}>
          {FORM_FIELDS.map((field) => (
            <ReadOnlyField
              key={field.key}
              label={field.label}
              value={form[field.key]}
              multiline={field.multiline}
              rows={field.rows}
            />
          ))}
        </Stack>

        {interactionId && (
          <>
            <Divider sx={{ my: 2.5 }} />
            <Typography variant="caption" color="text.secondary">
              Record ID: {interactionId}
            </Typography>
          </>
        )}
      </Box>
    </Paper>
  )
}
