# Quick Test Script for Dynamic Kafka Streaming

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "Dynamic Kafka Streaming - Quick Test" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

$baseUrl = "http://localhost:8000"

Write-Host "1. Testing Health Check..." -ForegroundColor Yellow
$response = Invoke-RestMethod -Uri "$baseUrl/health" -Method Get
Write-Host "✓ Health Check: " -ForegroundColor Green -NoNewline
Write-Host "$($response | ConvertTo-Json -Compress)"
Write-Host ""

Write-Host "2. Listing Users..." -ForegroundColor Yellow
$users = Invoke-RestMethod -Uri "$baseUrl/users" -Method Get
Write-Host "✓ Found $($users.count) users: " -ForegroundColor Green -NoNewline
Write-Host "$($users.users | ForEach-Object { $_.username }) "
Write-Host ""

Write-Host "3. Listing Topics from Database..." -ForegroundColor Yellow
$topics = Invoke-RestMethod -Uri "$baseUrl/topics/database" -Method Get
Write-Host "✓ Found $($topics.count) topics: " -ForegroundColor Green -NoNewline
Write-Host "$($topics.topics | ForEach-Object { $_.topic_name }) "
Write-Host ""

Write-Host "4. Creating a New Topic..." -ForegroundColor Yellow
$newTopic = @{
    topic = "test-topic-$(Get-Random -Maximum 1000)"
    description = "Test topic created by quick test script"
    created_by = "test-script"
    partitions = 2
} | ConvertTo-Json

$createResponse = Invoke-RestMethod -Uri "$baseUrl/topics/create" -Method Post -Body $newTopic -ContentType "application/json"
Write-Host "✓ Topic Created: " -ForegroundColor Green -NoNewline
Write-Host "$($createResponse.topic.topic_name) (Status: $($createResponse.topic.status))"
$topicName = $createResponse.topic.topic_name
Write-Host ""

Write-Host "5. Approving the Topic..." -ForegroundColor Yellow
$approveBody = @{
    topic_name = $topicName
    status = "approved"
} | ConvertTo-Json

$approveResponse = Invoke-RestMethod -Uri "$baseUrl/topics/approve" -Method Post -Body $approveBody -ContentType "application/json"
Write-Host "✓ Topic Approved: " -ForegroundColor Green -NoNewline
Write-Host "$($approveResponse.message)"
Write-Host ""

Write-Host "6. Creating a Test User..." -ForegroundColor Yellow
$newUser = @{
    username = "testuser-$(Get-Random -Maximum 1000)"
    email = "test-$(Get-Random -Maximum 1000)@example.com"
} | ConvertTo-Json

$userResponse = Invoke-RestMethod -Uri "$baseUrl/users/create" -Method Post -Body $newUser -ContentType "application/json"
Write-Host "✓ User Created: " -ForegroundColor Green -NoNewline
Write-Host "$($userResponse.user.username)"
$username = $userResponse.user.username
Write-Host ""

Write-Host "7. Subscribing User to Topic..." -ForegroundColor Yellow
$subscribeBody = @{
    username = $username
    topic_name = $topicName
} | ConvertTo-Json

$subResponse = Invoke-RestMethod -Uri "$baseUrl/subscriptions/subscribe" -Method Post -Body $subscribeBody -ContentType "application/json"
Write-Host "✓ Subscription Created: " -ForegroundColor Green -NoNewline
Write-Host "$username -> $topicName"
Write-Host ""

Write-Host "8. Publishing a Message..." -ForegroundColor Yellow
$message = @{
    topic = $topicName
    message = @{
        title = "Test Message"
        content = "This is a test message from quick test script"
        timestamp = (Get-Date -Format "o")
    }
    published_by = $username
} | ConvertTo-Json

$pubResponse = Invoke-RestMethod -Uri "$baseUrl/publish" -Method Post -Body $message -ContentType "application/json"
Write-Host "✓ Message Published: " -ForegroundColor Green -NoNewline
Write-Host "$($pubResponse.status)"
Write-Host ""

Write-Host "9. Checking User Subscriptions..." -ForegroundColor Yellow
$userSubs = Invoke-RestMethod -Uri "$baseUrl/subscriptions/user/$username" -Method Get
Write-Host "✓ User has $($userSubs.count) subscription(s)" -ForegroundColor Green
Write-Host ""

Write-Host "10. Checking Topic Messages..." -ForegroundColor Yellow
$messages = Invoke-RestMethod -Uri "$baseUrl/messages/topic/$topicName" -Method Get
Write-Host "✓ Found $($messages.count) message(s) in topic" -ForegroundColor Green
Write-Host ""

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "All Tests Completed Successfully! ✓" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "API Documentation: http://localhost:8000/docs" -ForegroundColor Cyan
