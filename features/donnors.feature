
Feature: Donnors donation drive management

  Scenario: View available donation drives
    Given the Donnors application is running
    When the donor opens the donation drives page
    Then the donation drives page should load successfully

  Scenario: Create a donation drive with target items
    Given the Donnors application is running
    When an organiser creates a drive called "Community Garden"
    Then the drive should be created successfully
    And the drive should contain "Garden gloves"

  Scenario: Make a valid item pledge
    Given the Donnors application is running
    When a donor pledges 2 "Winter coats"
    Then the pledge should be saved successfully

  Scenario: Reject a pledge exceeding the remaining target
    Given the Donnors application is running
    When a donor tries to pledge 100 "Winter coats"
    Then the pledge should be rejected because the target would be exceeded

  Scenario: Volunteer confirms a received pledge
    Given the Donnors application is running
    When a donor makes a pledge of 2 "Winter coats"
    And a volunteer confirms that pledge
    Then the pledge should no longer be waiting for confirmation
