import { test, expect } from '@playwright/test'

test.describe('Executive Brief Workflow', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/')
  })

  test('displays main navigation and tab structure', async ({ page }) => {
    // Check page title
    await expect(page).toHaveTitle(/MYCELIS Platform/)
    
    // Check main header
    await expect(page.getByText('Executive Brief Workflow')).toBeVisible()
    
    // Check navigation tabs
    await expect(page.getByRole('tab', { name: 'Deploy Team' })).toBeVisible()
    await expect(page.getByRole('tab', { name: 'Teams' })).toBeVisible()
    await expect(page.getByRole('tab', { name: 'Tasks' })).toBeVisible()
    await expect(page.getByRole('tab', { name: 'Results' })).toBeVisible()
  })

  test('Deploy Team tab is active by default', async ({ page }) => {
    // Deploy Team tab should be selected by default
    await expect(page.getByRole('tab', { name: 'Deploy Team' })).toHaveAttribute('aria-selected', 'true')
    
    // Should show deployment form
    await expect(page.getByText('Deploy Executive Briefing Team')).toBeVisible()
    await expect(page.getByText('Configure and deploy your AI team')).toBeVisible()
  })

  test('can navigate between tabs', async ({ page }) => {
    // Click Teams tab
    await page.getByRole('tab', { name: 'Teams' }).click()
    await expect(page.getByRole('tab', { name: 'Teams' })).toHaveAttribute('aria-selected', 'true')
    await expect(page.getByText('Executive Briefing Teams')).toBeVisible()

    // Click Tasks tab
    await page.getByRole('tab', { name: 'Tasks' }).click()
    await expect(page.getByRole('tab', { name: 'Tasks' })).toHaveAttribute('aria-selected', 'true')
    await expect(page.getByText('Executive Brief Tasks')).toBeVisible()

    // Click Results tab
    await page.getByRole('tab', { name: 'Results' }).click()
    await expect(page.getByRole('tab', { name: 'Results' })).toHaveAttribute('aria-selected', 'true')
    await expect(page.getByText('Executive Brief Results')).toBeVisible()
  })

  test('Deploy Team form has required fields', async ({ page }) => {
    // Check form elements exist
    await expect(page.getByLabel('Team Name')).toBeVisible()
    await expect(page.getByLabel('AI Provider')).toBeVisible()
    await expect(page.getByRole('button', { name: /deploy team/i })).toBeVisible()
  })

  test('Teams tab shows team management interface', async ({ page }) => {
    await page.getByRole('tab', { name: 'Teams' }).click()
    
    // Should show teams list or empty state
    await expect(page.getByText('Executive Briefing Teams')).toBeVisible()
    
    // Check for team management elements
    const hasTeams = await page.getByText('No teams deployed').isVisible().catch(() => false)
    const hasTeamsList = await page.getByText('Team Status').isVisible().catch(() => false)
    
    expect(hasTeams || hasTeamsList).toBe(true)
  })

  test('Tasks tab shows task management interface', async ({ page }) => {
    await page.getByRole('tab', { name: 'Tasks' }).click()
    
    await expect(page.getByText('Executive Brief Tasks')).toBeVisible()
    
    // Should show either tasks list or empty state
    const hasTasks = await page.getByText('No tasks created').isVisible().catch(() => false)
    const hasTasksList = await page.getByText('Task Status').isVisible().catch(() => false)
    
    expect(hasTasks || hasTasksList).toBe(true)
  })

  test('Results tab shows results interface', async ({ page }) => {
    await page.getByRole('tab', { name: 'Results' }).click()
    
    await expect(page.getByText('Executive Brief Results')).toBeVisible()
    
    // Should show either results or empty state
    const hasResults = await page.getByText('No completed tasks').isVisible().catch(() => false)
    const hasResultsList = await page.getByText('Analysis Results').isVisible().catch(() => false)
    
    expect(hasResults || hasResultsList).toBe(true)
  })

  test('health monitor link is accessible', async ({ page }) => {
    // Check health monitor navigation
    await expect(page.getByRole('link', { name: /health/i })).toBeVisible()
  })

  test('responsive design works on mobile viewport', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 667 })
    
    // Main content should still be visible
    await expect(page.getByText('Executive Brief Workflow')).toBeVisible()
    await expect(page.getByRole('tab', { name: 'Deploy Team' })).toBeVisible()
  })
})