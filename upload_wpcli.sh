#!/bin/bash
# Upload Facebook images to WordPress using WP-CLI

echo "============================================================"
echo "WORDPRESS UPLOAD - FACEBOOK IMAGES (WP-CLI)"
echo "============================================================"

# Configuration
WP_CONTAINER="mastermultitaskerchristchurchhandymanservices-2_wordpress"
IMAGE_DIR="/var/www/html/wp-content/uploads/facebook-import"
METADATA_FILE="facebook-data-new/image_metadata.json"

# Create upload directory in container
echo ""
echo "1. Creating upload directory..."
docker exec $WP_CONTAINER mkdir -p $IMAGE_DIR

# Copy images to container
echo ""
echo "2. Copying images to WordPress container..."
docker cp facebook-data-new/images/. $WP_CONTAINER:$IMAGE_DIR/

# Count images
TOTAL=$(ls facebook-data-new/images/*.jpg 2>/dev/null | wc -l)
echo "   Total images: $TOTAL"

# Upload images using WP-CLI
echo ""
echo "3. Uploading images to WordPress Media Library..."
echo "   (This may take a few minutes...)"

SUCCESS_COUNT=0
FAIL_COUNT=0

# Create a temporary script to run in the container
cat > /tmp/wp_upload_script.sh << 'SCRIPT'
#!/bin/bash
cd /var/www/html/wp-content/uploads/facebook-import
for img in *.jpg; do
    if [ -f "$img" ]; then
        # Extract post ID from filename (everything before first underscore)
        post_id=$(echo "$img" | cut -d'_' -f1)
        
        # Import to WordPress
        wp media import "$img" --title="Facebook Image $post_id" --alt="Handyman work by Master Multi-Tasker, Christchurch" --user=admin --allow-root --porcelain
        
        if [ $? -eq 0 ]; then
            echo "SUCCESS: $img"
        else
            echo "FAILED: $img"
        fi
    fi
done
SCRIPT

# Copy and execute script in container
docker cp /tmp/wp_upload_script.sh $WP_CONTAINER:/tmp/
docker exec $WP_CONTAINER chmod +x /tmp/wp_upload_script.sh
docker exec $WP_CONTAINER bash /tmp/wp_upload_script.sh 2>&1 | tee /tmp/wp_upload_log.txt

# Count results
SUCCESS_COUNT=$(grep -c "SUCCESS:" /tmp/wp_upload_log.txt || echo "0")
FAIL_COUNT=$(grep -c "FAILED:" /tmp/wp_upload_log.txt || echo "0")

echo ""
echo "============================================================"
echo "UPLOAD COMPLETE"
echo "============================================================"
echo "Total images: $TOTAL"
echo "Successfully uploaded: $SUCCESS_COUNT"
echo "Failed uploads: $FAIL_COUNT"
echo ""
echo "WordPress Media Library: http://localhost:8080/wp-admin/upload.php"
echo ""

# Cleanup
rm -f /tmp/wp_upload_script.sh /tmp/wp_upload_log.txt

echo "Done!"
