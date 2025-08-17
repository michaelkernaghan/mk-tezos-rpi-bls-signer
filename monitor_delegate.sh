#!/bin/bash

# Tezos Delegate Monitoring and Auto-Reactivation Script
# Monitors delegate status and automatically reactivates if deactivated

DELEGATE="tz1TGu6TN5GSez2ndXXeDX6LgUDvLzPLqgYV"
RPC_URL="https://rpc.seoulnet.teztnets.com"
LOG_FILE="/home/mike/tezos-rpi-bls-signer/delegate_monitor.log"

log_message() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

check_delegate_status() {
    local response=$(octez-client -E "$RPC_URL" rpc get /chains/main/blocks/head/context/delegates/"$DELEGATE" 2>/dev/null)
    
    if [ $? -ne 0 ]; then
        log_message "ERROR: Failed to query delegate status"
        return 1
    fi
    
    local deactivated=$(echo "$response" | grep '"deactivated"' | cut -d':' -f2 | tr -d ' ,')
    local missed_slots=$(echo "$response" | grep '"missed_slots"' | cut -d':' -f2 | tr -d ' ,')
    local remaining_slots=$(echo "$response" | grep '"remaining_allowed_missed_slots"' | cut -d':' -f2 | tr -d ' ,')
    
    log_message "Status - Deactivated: $deactivated, Missed: $missed_slots, Remaining: $remaining_slots"
    
    # Check if delegate is deactivated
    if [ "$deactivated" = "true" ]; then
        log_message "ALERT: Delegate is DEACTIVATED! Attempting reactivation..."
        reactivate_delegate
        return 2
    fi
    
    # Check if close to deactivation (less than 3 remaining missed slots)
    if [ ! -z "$remaining_slots" ] && [ "$remaining_slots" -lt 3 ]; then
        log_message "WARNING: Only $remaining_slots missed slots remaining before deactivation!"
        check_baker_status
    fi
    
    return 0
}

check_baker_status() {
    local baker_running=$(docker ps --format "{{.Names}}" | grep tezos-bls-baker)
    
    if [ -z "$baker_running" ]; then
        log_message "ALERT: Baker container is not running! Attempting restart..."
        restart_baker
    else
        log_message "Baker container is running: $baker_running"
        # Check for recent attestation attempts in logs
        local recent_logs=$(docker logs tezos-bls-baker --since="5m" 2>/dev/null | grep -i "attest")
        if [ -z "$recent_logs" ]; then
            log_message "WARNING: No recent attestation activity in baker logs"
        fi
    fi
}

restart_baker() {
    log_message "Stopping existing baker containers..."
    docker stop $(docker ps -q --filter ancestor=tezos/tezos:octez-v23.0-rc2) 2>/dev/null || true
    
    log_message "Starting new baker with BLS configuration..."
    docker run -d --name tezos-bls-baker --network host \
        -v ~/.tezos-client:/home/tezos/.tezos-client \
        --entrypoint /usr/local/bin/octez-baker \
        tezos/tezos:octez-v23.0-rc2 \
        -E "$RPC_URL" run remotely "$DELEGATE" \
        --liquidity-baking-toggle-vote pass \
        --dal-node https://dal-bootstrap-rpc.seoulnet.teztnets.com
    
    if [ $? -eq 0 ]; then
        log_message "Baker restarted successfully"
    else
        log_message "ERROR: Failed to restart baker"
    fi
}

reactivate_delegate() {
    log_message "Registering delegate to reactivate..."
    local result=$(octez-client -E "$RPC_URL" register key baker as delegate 2>&1)
    
    if echo "$result" | grep -q "successfully injected"; then
        local op_hash=$(echo "$result" | grep "Operation hash is" | cut -d"'" -f2)
        log_message "SUCCESS: Delegate reactivated with operation hash: $op_hash"
        
        # Wait for operation to be included
        sleep 30
        check_delegate_status
    else
        log_message "ERROR: Failed to reactivate delegate: $result"
    fi
}

check_bls_signer() {
    local response=$(curl -s http://10.0.0.1:7732/keys/tz4BeVDPwvFu2s6TacozUVhammffmN95GHzd 2>/dev/null)
    
    if echo "$response" | grep -q "public_key"; then
        log_message "BLS signer is responsive"
        return 0
    else
        log_message "WARNING: BLS signer not responsive"
        return 1
    fi
}

# Main monitoring loop
main() {
    log_message "Starting delegate monitoring for $DELEGATE"
    
    while true; do
        # Check BLS signer connectivity
        check_bls_signer
        
        # Check delegate status
        check_delegate_status
        status_result=$?
        
        # If delegate was reactivated, wait longer before next check
        if [ $status_result -eq 2 ]; then
            log_message "Sleeping 10 minutes after reactivation..."
            sleep 600  # 10 minutes
        else
            log_message "Next check in 5 minutes..."
            sleep 300  # 5 minutes
        fi
    done
}

# Run main function if script is executed directly
if [ "${BASH_SOURCE[0]}" == "${0}" ]; then
    main "$@"
fi
