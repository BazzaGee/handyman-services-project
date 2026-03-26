#!/usr/bin/env python3
"""
Bulk upload Facebook images to WordPress using WP-CLI via docker exec
"""

import json
import subprocess
import os
import time

# Configuration
CONTAINER = "mastermultitaskerchristchurchhandymanservices-2_wordpress"
LOCAL_IMAGE_DIR = "facebook-data-new/images"
CONTAINER_DIR = "/var/www/html/wp-content/uploads/facebook-import"
METADATA_FILE = "facebook-data-new/image_metadata.json"


def run_docker_command(cmd):
    """Run a docker exec command"""
    full_cmd = f"docker exec {CONTAINER} {cmd}"
    try:
        result = subprocess.run(
            full_cmd, shell=True, capture_output=True, text=True, timeout=60
        )
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "Timeout"


def copy_images_to_container():
    """Copy all images to WordPress container"""
    print("Copying images to WordPress container...")

    # Create directory
    subprocess.run(f"docker exec {CONTAINER} mkdir -p {CONTAINER_DIR}", shell=True)

    # Copy each image
    image_files = [f for f in os.listdir(LOCAL_IMAGE_DIR) if f.endswith(".jpg")]

    for idx, filename in enumerate(image_files, 1):
        local_path = os.path.join(LOCAL_IMAGE_DIR, filename)
        cmd = f'docker cp "{local_path}" {CONTAINER}:{CONTAINER_DIR}/'
        subprocess.run(cmd, shell=True, capture_output=True)

        if idx % 20 == 0:
            print(f"  Copied {idx}/{len(image_files)} images...")

    print(f"  OK Copied {len(image_files)} images to container")
    return True


def upload_single_image(filename, metadata):
    """Upload a single image using WP-CLI"""
    # Escape special characters for shell
    title = metadata["title"][:60].replace('"', '\\"').replace("'", "\\'")
    alt = metadata["alt_text"][:120].replace('"', '\\"').replace("'", "\\'")

    # Build WP-CLI command
    cmd = f'wp media import "{CONTAINER_DIR}/{filename}" --title="{title}" --alt="{alt}" --user=1 --allow-root --porcelain'

    success, stdout, stderr = run_docker_command(cmd)

    if success and stdout.strip().isdigit():
        media_id = int(stdout.strip())
        return True, media_id
    else:
        return False, stderr


def main():
    print("=" * 70)
    print("BULK UPLOAD TO WORDPRESS - WP-CLI")
    print("=" * 70)

    # Load metadata
    print("\n1. Loading image metadata...")
    with open(METADATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    images = data["images"]
    total = len(images)
    print(f"   Found {total} images")

    # Copy images to container
    print("\n2. Copying images to container...")
    if not copy_images_to_container():
        print("   ERROR: Failed to copy images")
        return

    # Upload images
    print("\n3. Uploading images via WP-CLI...")
    print("   (This may take 10-15 minutes for 119 images)")
    print()

    successful = []
    failed = []

    for idx, img_data in enumerate(images, 1):
        filename = img_data["filename"]
        metadata = img_data["wordpress_metadata"]

        print(f"   [{idx:3d}/{total}] {filename}...", end=" ", flush=True)

        success, result = upload_single_image(filename, metadata)

        if success:
            print(f"OK ID:{result}")
            successful.append(
                {
                    "filename": filename,
                    "media_id": result,
                    "post_id": img_data["post_id"],
                }
            )
        else:
            print(f"FAIL {str(result)[:50]}")
            failed.append({"filename": filename, "error": str(result)})

        # Small delay to avoid overwhelming WordPress
        time.sleep(0.5)

    # Save report
    print("\n\n4. Saving upload report...")
    report = {
        "upload_date": data["extraction_date"],
        "total_images": total,
        "successful": len(successful),
        "failed": len(failed),
        "successful_uploads": successful,
        "failed_uploads": failed,
    }

    with open(
        "facebook-data-new/wordpress_upload_report.json", "w", encoding="utf-8"
    ) as f:
        json.dump(report, f, indent=2)

    # Summary
    print("\n" + "=" * 70)
    print("UPLOAD COMPLETE")
    print("=" * 70)
    print(f"Total images: {total}")
    print(f"Successfully uploaded: {len(successful)}")
    print(f"Failed uploads: {len(failed)}")
    print(f"\nWordPress Media Library: http://localhost:8080/wp-admin/upload.php")
    print(f"Report: facebook-data-new/wordpress_upload_report.json")

    if successful:
        print(f"\nOK {len(successful)} images are now in WordPress!")
        print(
            f"  Media IDs: {successful[0]['media_id']} to {successful[-1]['media_id']}"
        )


if __name__ == "__main__":
    main()
