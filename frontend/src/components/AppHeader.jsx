import LocalHospitalOutlinedIcon from '@mui/icons-material/LocalHospitalOutlined'
import { AppBar, Box, Chip, Toolbar, Typography } from '@mui/material'

export default function AppHeader() {
  return (
    <AppBar
      position="static"
      elevation={0}
      sx={{
        bgcolor: '#ffffff',
        borderBottom: '1px solid',
        borderColor: 'divider',
        color: 'text.primary',
      }}
    >
      <Toolbar sx={{ gap: 2, py: 1 }}>
        <Box
          sx={{
            width: 40,
            height: 40,
            borderRadius: 2,
            bgcolor: 'primary.main',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          <LocalHospitalOutlinedIcon sx={{ color: '#fff', fontSize: 22 }} />
        </Box>

        <Box sx={{ flex: 1 }}>
          <Typography variant="h6" color="primary.dark" lineHeight={1.2}>
            AI-First CRM
          </Typography>
          <Typography variant="caption" color="text.secondary">
            HCP Log Interaction Module
          </Typography>
        </Box>

        <Chip
          label="AI-Controlled Form"
          size="small"
          sx={{
            bgcolor: 'primary.main',
            color: '#fff',
            fontWeight: 600,
            display: { xs: 'none', sm: 'flex' },
          }}
        />
      </Toolbar>
    </AppBar>
  )
}
