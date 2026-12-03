#!/bin/bash
df -h | grep "sda2" | awk '{printf "%s / %s", $3, $2}' | sed 's/G/ GB/g'
