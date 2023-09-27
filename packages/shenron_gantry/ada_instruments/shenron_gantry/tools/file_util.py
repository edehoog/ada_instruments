import json
import os
import shutil
import time
import logging
logger = logging.getLogger(__name__)


def write_json(name, filepath, data):
    """
    Creates a .json file containing the metadata
    :param name: Name for the metadata file
    :param filepath: Folder location to save the metadata to
    :return json_file: Filename of the .json
    """

    # create filename with .json extension
    json_file = name + '.json'

    # save the dictionary as json
    with open(os.path.join(filepath, json_file), 'w') as outfile:
        json.dump(data, outfile)

    # return the filename
    return json_file


def empty_folder(folder_path):
    """
    Deletes the contents of the specified folder
    :param folder_path: Location of folder to be emptied
    """

    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)
        try:
            if os.path.isfile(file_path) or os.path.islink(file_path):
                os.unlink(file_path)
            elif os.path.isdir(file_path):
                shutil.rmtree(file_path)
        except Exception as e:
            print('Failed to delete %s. Reason: %s' % (file_path, e))


def move_file(filename, src_path, dst_path):
    """
    Moves file from source directory to destination directory
    :param filename: Original filename
    :param src_path: Path to folder containing original file
    :param dst_path: Path to folder where the file is to be moved to
    """

    src = os.path.join(src_path, filename)
    shutil.move(src, dst_path)


def rename_duplicate_file(filename, directory):
    """
    Checks the directory if there is already a file with the same name as filename.
    If there is, it renames the filename as filename(i) with integer i for the number of instances of the file
    :param filename: (str) name of the file to be checked
    :param directory: (path-like str) directory to be checked
    :return new_filename: (str) renamed filename
    """

    file_exists = True
    count = 0
    new_name = filename

    while file_exists is True:
        if os.path.exists(os.path.join(directory, new_name)):
            count += 1
            root, ext = os.path.splitext(filename)
            new_name = root + '(' + str(count) + ')' + ext
        else:
            file_exists = False

    return new_name


def ensure_directory_exists(directory):
    """
    Checks if directory exists.  If not, it creates it.
    :param directory: (path-like str) directory to be checked/created
    """

    try:
        if not os.path.exists(directory):
            os.makedirs(directory)
    except OSError:
        logger.exception('Error creating directory. ' + directory)


def rename_with_timeout(old_name, new_name, directory, timeout=20):
    """
    Renames a file but includes a retry & timeout in case it fails the first time
    :param old_name: original filename
    :param new_name: new filename
    :param directory: folder that the file exists in
    :param timeout: number of retries before ending the loop
    """

    src = directory + old_name
    dst = directory + new_name
    rename_success = False
    count = 1
    # Try [timeout] times to rename file (in case of timing errors with file output)
    while rename_success is False:
        if count < timeout:
            try:
                os.rename(src, dst)
                rename_success = True
            except:
                count += 1
                time.sleep(3)
                logger.info(f"Rename failed, trying attempt {count}...")
        else:
            try:
                os.rename(src, dst)
                rename_success = True
            except:
                logger.exception('Error: could not rename file ' + name)
                break


def save_csv(file_name, base_file_path, data):
    """
    Saves dataframe data as a .csv
    """
    if not os.path.exists(base_file_path):
        os.makedirs(base_file_path)

    filepath = os.path.join(base_file_path, file_name + '.csv')
    root, ext = os.path.splitext(filepath)
    count = 1

    while os.path.exists(filepath):
        filepath = root + '(' + str(count) + ')' + ext
        count += 1

    data.to_csv(filepath)

    return filepath